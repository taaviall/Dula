"""
PROJEKTI NIMI: Dula

AUTORID:
- Kaarel Karukäpp
- Taavi All

PROJEKTI KIRJELDUS:
Dula on rakendus, mis võimaldab kasutajal hallata
oma igapäevaseid harjumusi ja treeninguid,
salvestada andmeid ning jälgida oma edusamme
statistika abil.

PROGRAMMI KÄIVITAMINE:
1. Veendu, et arvutisse on paigaldatud Python.
2. Ava projekti kaust terminalis.
3. Paigalda vajalikud teegid, kui need pole olemas.
4. Käivita programm käsuga:

   python main.py
   või
   py main.py

KASUTAMINE:
Programmi kaudu saab lisada ja hallata harjumusi,
registreerida treeninguid ning vaadata statistikat.

"""


import customtkinter
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, date, timedelta
import calendar
import harjumus
import treening
import statistika2
import matplotlib
import os

#Ütleb customtkinterile et see kasutaks dula_theme2.json oma värvide valimiseks
customtkinter.set_default_color_theme(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dula_theme2.json"))

#Muudab graafikute värve statistika vahelehel
matplotlib.rcParams.update({
    "figure.facecolor": "#021024",
    "axes.facecolor":   "#021024",
    "axes.edgecolor":   "#888888",
    "axes.labelcolor":  "#DCE4EE",
    "text.color":       "#DCE4EE",
    "xtick.color":      "#DCE4EE",
    "ytick.color":      "#DCE4EE",
    "grid.color":       "#444444",
    "axes.grid":        True,
})

customtkinter.set_appearance_mode("Dark") 

KÕIK_HARJUMUSED = "Kõik harjumused" # rippmenüü valik, mis näitab kõiki harjumusi korraga

# Tagastab tänase kuupäeva tekstina kujul PP.KK.AAAA, näiteks "16.12.2026"
def tänane_tekst():
    return datetime.today().strftime("%d.%m.%Y")

#Kuupäeva valimise kalender (hüpikaken)
class Kuupäeva_valija(customtkinter.CTkToplevel):
    """Väike kalendriaken kuupäeva valimiseks."""
    # parent = aken, mille peale see avatakse; algne_tekst = kuupäev, mis väljal praegu on;
    # nupp = widget, mille alla aken paigutatakse; tagasikutse = funktsioon, mida kutsutakse valitud kuupäevaga
    def __init__(self, parent, algne_tekst, nupp, tagasikutse):
        super().__init__(parent)
        self.title("Vali kuupäev")
        self.resizable(False, False)       # akna suurust ei saa muuta
        self.configure(fg_color="#052659")
        self.tagasikutse = tagasikutse     # salvestame, et vali() saaks seda hiljem välja kutsuda

        # Püüame väljal oleva teksti kuupäevaks tõlkida; kui ei õnnestu, kasutame tänast päeva
        iso = treening.loe_kuupäev(algne_tekst)
        if iso:
            valitud = datetime.strptime(iso, "%Y-%m-%d").date()
        else:
            valitud = date.today()
        self.valitud = valitud             # praegu esile tõstetud päev
        self.aasta = valitud.year          # kalendris näidatav aasta
        self.kuu = valitud.month           # kalendris näidatav kuu

        # Päis: eelmine kuu, kuu nimi, järgmine kuu
        päis = customtkinter.CTkFrame(self, fg_color="transparent")
        päis.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        päis.grid_columnconfigure(1, weight=1)   # keskmine veerg (kuu nimi) võtab vaba ruumi
        customtkinter.CTkButton(päis, text="◀", width=32, command=lambda: self.liigu(-1)).grid(row=0, column=0)
        self.kuu_label = customtkinter.CTkLabel(päis, text="", font=("Arial", 16))
        self.kuu_label.grid(row=0, column=1)
        customtkinter.CTkButton(päis, text="▶", width=32, command=lambda: self.liigu(1)).grid(row=0, column=2)

        # Päevade ruudustik (selle sisu joonistab joonista())
        self.ruudustik = customtkinter.CTkFrame(self, fg_color="#5483B3", corner_radius=8)
        self.ruudustik.grid(row=1, column=0, padx=10, pady=5)

        # Kiirnupud "Täna" ja "Eile", mis valivad kohe vastava päeva
        kiir = customtkinter.CTkFrame(self, fg_color="transparent")
        kiir.grid(row=2, column=0, padx=10, pady=(5, 10), sticky="ew")
        kiir.grid_columnconfigure((0, 1), weight=1)
        customtkinter.CTkButton(kiir, text="Täna", command=lambda: self.vali(date.today())).grid(row=0, column=0, padx=(0, 5), sticky="ew")
        customtkinter.CTkButton(kiir, text="Eile", command=lambda: self.vali(date.today() - timedelta(days=1))).grid(row=0, column=1, padx=(5, 0), sticky="ew")

        self.joonista()                    # joonistab esimest korda kuu päevad

        # Paneme akna nupu alla ja teeme selle modaalseks (kuni suletud, ei saa peaaknaga tegeleda)
        self.update_idletasks()            # arvutab akna mõõdud enne positsioneerimist
        self.geometry(f"+{nupp.winfo_rootx()}+{nupp.winfo_rooty() + nupp.winfo_height() + 5}")
        self.transient(parent.winfo_toplevel())   # aken jääb peaakna peale
        self.after(150, self.fookusta)     # fookus antakse viivitusega, sest aken pole kohe valmis

    # Toob akna ette, annab sellele fookuse ja blokeerib peaakna (grab_set)
    def fookusta(self):
        try:
            self.lift()
            self.focus_force()
            self.grab_set()
        except Exception:
            pass   # kui aken jõuti vahepeal sulgeda, siis ignoreerime vea

    # Liigub kuu võrra edasi (+1) või tagasi (-1), aasta vahetub detsembrist jaanuarini
    def liigu(self, samm):
        self.kuu += samm
        if self.kuu < 1:
            self.kuu = 12
            self.aasta -= 1
        elif self.kuu > 12:
            self.kuu = 1
            self.aasta += 1
        self.joonista()

    # Kutsutakse päeva valimisel: annab kuupäeva tagasi (pane_kuupäev) ja sulgeb akna
    def vali(self, päev):
        self.tagasikutse(päev)
        self.destroy()

    # Kustutab vanad päevanupud ja joonistab valitud kuu päevad uuesti
    def joonista(self):
        for widget in self.ruudustik.winfo_children():
            widget.destroy()
        kuud = ["Jaanuar", "Veebruar", "Märts", "Aprill", "Mai", "Juuni", "Juuli",
                "August", "September", "Oktoober", "November", "Detsember"]
        self.kuu_label.configure(text=f"{kuud[self.kuu - 1]} {self.aasta}")

        # Nädalapäevade nimed esimesse ritta
        for veerg, nimi in enumerate(("E", "T", "K", "N", "R", "L", "P")):
            customtkinter.CTkLabel(self.ruudustik, text=nimi, text_color="#021024", width=36).grid(row=0, column=veerg, padx=2, pady=(6, 2))

        täna = date.today()
        # calendar.monthcalendar annab nädalate listi, kus 0 tähendab "see ei ole selle kuu päev"
        for rida, nädal in enumerate(calendar.monthcalendar(self.aasta, self.kuu), start=1):
            for veerg, päev in enumerate(nädal):
                if päev == 0:
                    continue   # tühi lahter kuu alguses/lõpus
                see_päev = date(self.aasta, self.kuu, päev)
                # Värv: valitud päev sinine, tänane roheline, ülejäänud tumesinised
                if see_päev == self.valitud:
                    värv = "#3B8ED0"
                elif see_päev == täna:
                    värv = "#2E7D32"
                else:
                    värv = "#052659"
                # p=see_päev on vajalik, et iga nupp jätaks meelde oma päeva (lambda trikk)
                customtkinter.CTkButton(self.ruudustik, text=str(päev), width=36, height=30,
                                        fg_color=värv, hover_color="#3B8ED0",
                                        command=lambda p=see_päev: self.vali(p)
                                        ).grid(row=rida, column=veerg, padx=2, pady=2)
                
#-----------------------
#Pea akna ülesehitus
#-----------------------
class App(customtkinter.CTk):
    """Programmi põhiaken, mis sisaldab külgmenüüd ja kolme lehte."""
    def __init__(self):
        """Loob akna, külgmenüü ning lehed Harjumused, Statistika ja Treening."""
        super().__init__()
        self.title("Projekt Dula")
        self.geometry("1000x700")
        
        #Frame sisene ülesehitus, 1 rida ja 2 veergu
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        #Kõrvalmenüü ülesehitus, 1 rida ja 1 veerg 
        self.navigation = KõrvalMenüü(self, controller=self)
        self.navigation.grid(row=0, column=0, sticky="nesw")

        #Kõrvalmenüü valikute ülesehitus
        self.Harjumused_frame = Harjumused_frame(self, controller=self)
        self.Statistika_frame = Statistika_frame(self, controller=self)
        self.Treening_frame = Treening_frame(self, controller=self)
        self.Harjumused_frame.grid(row=0, column=1, sticky="nsew")
        self.Statistika_frame.grid(row=0, column=1, sticky="nsew")
        self.Treening_frame.grid(row=0, column=1, sticky="nsew")

        
class KõrvalMenüü(customtkinter.CTkFrame):
    """Külgmenüü nuppudega, millega saab lehtede vahel vahetada."""
    def __init__(self, parent, controller):
        """Loob külgmenüü pealkiri ja kolm navigatsiooninuppu."""
        super().__init__(parent)
        #controller -- põhiaken (App)
        self.controller = controller
        self.configure(fg_color="#021024")
        
        #Kõrvalmenüü tiitel
        title = customtkinter.CTkLabel(self, text = "Navigatsioon", anchor = "center", font=("Arial", 20))
        title.grid(row = 0, column = 0, padx =(20, 20))
        
        #Kõrvalmenüü nupud
        harjumus_nupp = customtkinter.CTkButton(self, text = "Harjumused", anchor = "center", border_color = "#3B8ED0", border_width=2, command=self.harjumus_nupp_event)
        harjumus_nupp.grid(row=1, column=0, padx=(20, 20), pady=(15,15))
        
        statistika_nupp = customtkinter.CTkButton(self,text="Statistika", anchor="center", border_color="#3B8ED0", border_width=2, command=self.statistika_nupp_event)
        statistika_nupp.grid(row=2, column=0, padx=(20, 20), pady=(15,15))
        
        treening_nupp = customtkinter.CTkButton(self,text="Treening", anchor="center", border_color="#3B8ED0", border_width=2, command=self.treening_nupp_event)
        treening_nupp.grid(row=3, column=0, padx=(20, 20), pady=(15,15))

    def harjumus_nupp_event(self):
        """Toob lehe Harjumused nähtavale."""
        self.controller.Harjumused_frame.tkraise()
    def statistika_nupp_event(self):
        """Toob lehe Statistika nähtavale."""
        self.controller.Statistika_frame.tkraise()
    def treening_nupp_event(self):
        """Toob lehe Treening nähtavale."""
        self.controller.Treening_frame.tkraise()

#------------------------------------
#Harjumuse frame ja selle alam framed
#------------------------------------
class Harjumused_frame(customtkinter.CTkFrame):
    """Harjumuste leht, mis sisaldab alamlehti "Täna" ja "Ülevaade"."""
    def __init__(self, parent, controller):
        """Loo ülariba nupud ja mõlemad alamlehed."""
        super().__init__(parent)
        #controller -- põhiaken (App)
        self.controller = controller
        
        #Ruudustiku ülesehitus
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure((0, 1), weight=1)
        
        #Ülemise riba nupud
        harjumus_nupp_täna = customtkinter.CTkButton(self, text = "Täna", anchor = "center",  border_color = "#3B8ED0", border_width=2, command=self.harjumus_nupp_täna_event)
        harjumus_nupp_täna.grid(row=0, column=0, padx=(20, 20), pady=(15,15))
        
        harjumus_nupp_ülevaade = customtkinter.CTkButton(self, text = "Ülevaade", anchor = "center", border_color = "#3B8ED0", border_width=2, command=self.harjumus_nupp_ülevaade_event)
        harjumus_nupp_ülevaade.grid(row=0, column=1, padx=(20, 20), pady=(15,15))
        
        #Loob alamlehed täna ja ülevaade
        self.täna_frame = Harjumused_täna_frame(self)
        self.ülevaade_frame = Harjumused_ülevaade_frame(self)
        self.täna_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self.ülevaade_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")
        
    def harjumus_nupp_täna_event(self):
        """Toob alamlehe "Täna" teiste peale nähtavale."""
        self.täna_frame.tkraise() # tkraise() toob "täna" frame teiste frameide peale nähtavale.
    def harjumus_nupp_ülevaade_event(self):
        """Toob alamlehe "Ülevaade" teiste peale nähtavale."""
        self.ülevaade_frame.tkraise() # tkraise() toob "ülevaade" frame teiste frameide peale nähtavale.

class Harjumused_täna_frame(customtkinter.CTkFrame):
    """Alamleht, kus saab harjumusi lisada, kustutada ja tänaseks täidetuks märkida."""
    def __init__(self, parent):
        super().__init__(parent)
        
        # Frame ülesehitus, 2 rida ja 3 veergu, uniform="veerg" teeb veerud ühtlaseks
        self.grid_columnconfigure(0, weight=1, uniform="veerg")
        self.grid_columnconfigure(1, weight=1, uniform="veerg")
        self.grid_columnconfigure(2, weight=2, uniform="veerg")  # viimane veerg on 2x laiem kui teised
        self.grid_rowconfigure(1, weight=1) # 2. rida võtab kõik vaba ruumi enda alla
        
        #Uue harjumuse loomise widgetid
        self.lisa_nupp = customtkinter.CTkButton(self, text="Lisa harjumus", command=self.lisa_harjumus)
        self.lisa_nupp.grid(row=0, column=0, padx=20, pady=10, sticky="nsew")
        
        self.kustuta_nupp = customtkinter.CTkButton(self, text="Kustuta harjumus", command = self.kustuta_nupp__event, fg_color="#B5524F", hover_color="#8E3F3D")
        self.kustuta_nupp.grid(row=0, column=1, padx=20, pady=10, sticky="nsew")
        
        self.entry = customtkinter.CTkEntry(self, placeholder_text="Sisesta harjumuse nimi")
        self.entry.grid(row=0, column=2, padx=20, pady=(20, 10), sticky="nsew")
        self.vaikimisi_värv = self.entry.cget("placeholder_text_color") # Salvestab praeguse värvi, et hiljem saaks taastada
        
        # Loob kaks alam akent, mis lähevad kõrvuti
        self.kõik_harjumused_frame = customtkinter.CTkScrollableFrame(self, label_text="harjumused")
        self.kõik_harjumused_frame.grid(row=1, column=0, columnspan = 2, padx=20, pady=10, sticky="nsew")
        self.kõik_harjumused_frame.grid_columnconfigure(0, weight=1)
        self.kõik_harjumused_frame.configure(fg_color="#021024")
        
        self.tehtud_harjumused_frame = customtkinter.CTkScrollableFrame(self, label_text="tehtud")
        self.tehtud_harjumused_frame.grid(row=1, column=2, padx=20, pady=10, sticky="nsew")
        self.tehtud_harjumused_frame.grid_columnconfigure(0, weight=1)
        self.tehtud_harjumused_frame.configure(fg_color="#021024")
        
        self.joonista_harjumused()
        
        
    def kustuta_nupp__event(self):
        """Kustutab harjumuse, mille nimi on sisestusväljal"""
        sisestatud = self.entry.get().strip()

        # Otsib salvestatud nime, mis klapib suurtähtedest sõltumata.
        # next(...) võtab esimese leitud nime või None, kui ühtegi ei leitud.
        leitud = next((h for h in harjumus.harjumuste_list if h.lower() == sisestatud.lower()), None)

        if leitud:
            harjumus.kustuta_harjumus(leitud)   # kustutab leitud harjumuse
            self.entry.delete(0, "end")
            self.focus()
            self.entry.configure(placeholder_text="Sisesta harjumuse nimi", placeholder_text_color=self.vaikimisi_värv)
            self.joonista_harjumused()
        else:
            self.entry.delete(0, "end")
            self.focus()
            self.entry.configure(placeholder_text="Sellist harjumust ei ole", placeholder_text_color="red")
        
                
    def lisa_harjumus(self, event=None):
        """Lisab sisestusväljale kirjutatud harjumus.

        event -- vaikimisi None, nii saab meetodit kutsuda nii nupuvajutuse kui ka
        klahvisündmusega (nt Enter). Veateade ilmub sisestusvälja placeholderina.
        """
        nimi = self.entry.get().strip()
        if not nimi:
            return
        veateade = harjumus.lisa_harjumus(nimi) #Kontrollib imporditud fuktsiooniga kas sisend sobib, kui sobib tagastab ""
        self.entry.delete(0, "end") # Puhastab tekstivälja
        self.focus()
        if veateade:
            # Kui tekkis viga, näitab veateadet punasena placeholder-tekstina
            self.entry.configure(placeholder_text=veateade, placeholder_text_color="red")
        else:
            #Taastab algse värvi ja teksti
            self.entry.configure(placeholder_text="Sisesta harjumuse nimi", placeholder_text_color=self.vaikimisi_värv)
            self.joonista_harjumused() #Harjumuste list uuendatakse
            
    def muuda_kas_tehtud(self, name):
        """Vahetab harjumuse tänane märge: pane täidetuks või võta märge ära."""
        # Kui harjumus ei olnud enne täidetute listis, lisab sinna, muidu võtab ära
        harjumus.vaheta_täidetud(name, datetime.today().strftime('%Y-%m-%d'))
        self.joonista_harjumused()
            
    def joonista_harjumused(self):
        """Joonistab mõlemad nimekirjad uuesti: kõik harjumused ja täna tehtud."""
        # Hävitab vanad widgetid ja loob uued listi järgi
        for widget in self.kõik_harjumused_frame.winfo_children():
            widget.destroy()

        # Tekitab listi rows[(index, harjumuse_nimi)]
        rows = list(enumerate(harjumus.harjumuste_list))
        
        # tekitab igas rows harjumuse nime ja nupu, mis kutsub välja muuda_kas_tehtud()
        for row, (index, (name)) in enumerate(rows):
            name_label = customtkinter.CTkLabel(self.kõik_harjumused_frame, text=name, anchor="w")
            name_label.grid(row=row, column=0, padx=(5, 10), pady=2, sticky="ew")

            remove_button = customtkinter.CTkButton(self.kõik_harjumused_frame, text="Muuda", width=70,
                                                    command=lambda name=name: self.muuda_kas_tehtud(name))
            remove_button.grid(row=row, column=2, padx=(0, 5), pady=2)
        
        # Hävitab vanad widgetid ja loob uued listi järgi
        for widget in self.tehtud_harjumused_frame.winfo_children():
            widget.destroy()
        
        täna = datetime.today().strftime('%Y-%m-%d')
        # Tekitab listi rows[(index, harjumuse_nimi)]
        rows = [nimi for nimi, kuupäev in harjumus.täidetud_list if kuupäev == täna]

        # tekitab igas rows harjumuse nime ja nupu, mis kutsub välja muuda_kas_tehtud()
        for row, name in enumerate(rows):
            name_label = customtkinter.CTkLabel(self.tehtud_harjumused_frame, text=name, anchor="w")
            name_label.grid(row=row, column=0, padx=(5, 10), pady=2, sticky="ew")

            remove_button = customtkinter.CTkButton(self.tehtud_harjumused_frame, text="Muuda", width=70,
                                                    command=lambda name=name: self.muuda_kas_tehtud(name))
            remove_button.grid(row=row, column=2, padx=(0, 5), pady=2)


class Harjumused_ülevaade_frame(customtkinter.CTkFrame):
    """Alamleht, mis näitab kuukalendrit ja seda, millistel päevadel harjumus täideti.

    Rippmenüüst saab valida kuu ning ühe harjumuse või kõik harjumused korraga.
    """
    def __init__(self, parent):
        """Loob kuu- ja harjumusevaliku ning kalendrikaardi."""
        super().__init__(parent) #Kutsub välja vanema __init__ funktsiooni
        # Loob 8x8 gridi, kuhu kalender tekitada
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)   # the card takes all the free space
            
        # Salvestab aasta ja kuu, hetkel ainult praegused
        self.aasta = datetime.today().strftime('%Y')
        self.kuu = datetime.today().strftime('%m')
        self.kuud = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]
        
        self.päeva_labelid = []  # Tekitab tühja listi, kuhu tekitan päevade widgetid kalendris
        
        # Ülemine valikriba: aasta, kuu ja harjumuse valikuga
        self.päis = customtkinter.CTkFrame(self, fg_color="transparent")
        self.päis.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 0))
        self.päis.grid_columnconfigure(0, weight=1)

        self.kuu_label = customtkinter.CTkLabel(self.päis, text=self.aasta+"-"+self.kuu, font=("Arial", 20))
        self.kuu_label.grid(row=0, column=0, sticky="ew")
        
        self.kuu_valik = customtkinter.CTkOptionMenu(self.päis, values=self.kuud, command=self.muuda_kuu, text_color="#C1E8FF")
        self.kuu_valik.grid(row=0, column=2, sticky="ew")
        self.kuu_valik.set(self.kuu)

        self.harjumus_valik = customtkinter.CTkOptionMenu(self.päis, values=[KÕIK_HARJUMUSED], command=self.muuda_harjumus, text_color="#C1E8FF")
        self.harjumus_valik.grid(row=0, column=1, sticky="ew")
        self.harjumus_valik.set(KÕIK_HARJUMUSED)
        
        #Loob kalendri jaoks uue vahelehe, 7x7 gridiga
        self.kaart = customtkinter.CTkFrame(self, fg_color="#5483B3", corner_radius=10)
        self.kaart.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        for veerg in range(7):
            self.kaart.grid_columnconfigure(veerg, weight=1, uniform="veerg")
        for rida in range(7):
            self.kaart.grid_rowconfigure(rida, weight=1, uniform="rida")
        
        # kontrollib mis päevadel valitud harjumus on täidetud
        self.nädalapäevad()
        self.uuenda_päevad_nädalas()
        
    # Kutsutakse välja, kui kuu rippmenüüst valitakse uus kuu.
    def muuda_kuu(self, valik):
        """Vahetab kuud ja joonistab kalendri uuesti."""
        self.kuu = valik
        # Uuendab ülal olevat pealkirja kujule AAAA-KK.
        # int() teeb tekstist arvu ja :02d lisab ühekohalisele kuule nulli ette ("5" -> "05")
        self.kuu_label.configure(text=self.aasta + "-" + f"{int(self.kuu):02d}")

        # Joonistab kalendri uuesti
        self.uuenda_päevad_nädalas()
        
    def nädalapäevad(self):
        """Loob kalendri ülaserva nädalapäevade lühendid"""
        nädalapäevad = ("E", "T", "K", "N", "R", "L", "P",)
            
        for i in range(0, 7):
            label = customtkinter.CTkLabel(self.kaart, text=nädalapäevad[i], text_color="#021024")
            label.grid(row=0, column=i)
    
    # Funktsioon mida kutsutakse välja iga kord kui mõni valikutest muudetakse
    def uuenda_päevad_nädalas(self):
        """Joonistab valitud kuu päevad uuesti ja värvib need täitmise järgi.

        Ühe harjumuse puhul on päev roheline (tehtud) või punane (tegemata).
        Valiku "kõik harjumused" puhul on päev roheline - kõik on tehtud,
        kollane - osa on tehtud, ja punane - ühtegi pole tehtud.
        """
            # Loob kaheastmelise listi selle aasta selle kuu nädalate ja nende päevadega stiilis [[0, 0, 1, 2, 3, 4, 5][6, 7, 8, 9, 10, 11, 12]], kui päev on 0, siis see ei ole selle kuu päev
            nädalad = calendar.monthcalendar(int(self.aasta), int(self.kuu))
            
            # Puhastab akna vanadest widgetitest
            for label in self.päeva_labelid:
                label.destroy()
            self.päeva_labelid.clear()
            
            # tekitab uued widgetid, salvestab rea ja veeru eraldi, et saaks seda positsioneerida
            #Kontrollib kas päev on selle kuu "nädalad" listis
            for rida, nädal in enumerate(nädalad, start=1):
                for veerg, päev in enumerate(nädal, start=0):
                    if päev != 0: 
                        # tekitab widgetid ilma .grid()-ita
                        kuupäev = f"{int(self.aasta)}-{int(self.kuu):02d}-{päev:02d}"
                        valik = self.harjumus_valik.get()
                        lisa = {}   # lisaseaded labelile (nt tekstivärv)

                        if valik == KÕIK_HARJUMUSED:
                            # Kõik harjumused korraga: roheline = kõik tehtud, kollane = osa tehtud, punane = ühtegi pole
                            kõik = harjumus.anna_harjumused()
                            tehtud = sum(1 for h in kõik if harjumus.kas_täidetud(h, kuupäev))
                            if kõik and tehtud == len(kõik):
                                värv = "#2E7D32"
                            elif tehtud > 0:
                                värv = "#D4A72C"
                                lisa["text_color"] = "#021024"   # tume tekst, et kollasel loetav oleks
                            else:
                                värv = "#B5524F"
                        else:
                            # Üks harjumus: roheline = tehtud, punane = tegemata
                            värv = "#2E7D32" if harjumus.kas_täidetud(valik, kuupäev) else "#B5524F"

                        uus_label = customtkinter.CTkLabel(self.kaart, text=str(päev), fg_color=värv, **lisa)
                            
                        #Tekitab widgetitile .grid()-i
                        uus_label.grid(row=rida, column=veerg, sticky="nsew", padx=2, pady=2)
                        
                        # Salvestab widgetid listi, et saaks hiljem muuta või kustutada
                        self.päeva_labelid.append(uus_label)
                        
    # Kutsutakse välja kui dropdown menüüs uus valik tehakse
    def muuda_harjumus(self, valik):
        """Joonistab kalender uuesti, kui rippmenüüst valiti uus harjumus."""
        self.uuenda_päevad_nädalas()
                    
    def tkraise(self):
        """Uuendab harjumuste valiku ja kalendri ning toob alamlehe nähtavale."""
        # Koostab listi kõikidest harjumuste nimedest
        harjumused = [KÕIK_HARJUMUSED]
        for harjumus1 in harjumus.anna_harjumused():
            if harjumus1 not in harjumused:
                harjumused.append(harjumus1)

        # Uuendab rippmenüü valikud
        self.harjumus_valik.configure(values=harjumused)

        # Kui praegu valitud harjumust enam listis pole, valib esimese
        if self.harjumus_valik.get() not in harjumused:
            self.harjumus_valik.set(KÕIK_HARJUMUSED)
        self.uuenda_päevad_nädalas()

        # Toob frame nähtavale
        super().tkraise()
        
#------------------------------------
#Treening frame ja selle alam framed
#------------------------------------
        
class Treening_frame(customtkinter.CTkFrame):
    """Treeningute leht: sisestusvormi, ajaloo nimekirja ning salvestus- ja kustutusnupuga."""
    def __init__(self, parent, controller):
        """Loob treeningu sisestusväljad, nupud ja ajaloo nimekirja.

        controller - põhiaken (App)
        """
        super().__init__(parent) #Kutsub välja vanema __init__ funktsiooni

        # Frame ülesehitus, 6 veergu ja 3 rida
        self.grid_columnconfigure(0, weight=1, uniform="veerg")
        self.grid_columnconfigure(1, weight=1, uniform="veerg")
        self.grid_columnconfigure(2, weight=1, uniform="veerg")
        self.grid_columnconfigure(3, weight=1, uniform="veerg")
        self.grid_columnconfigure(4, weight=1, uniform="veerg")
        self.grid_columnconfigure(5, weight=2, uniform="veerg")
        self.grid_rowconfigure(2, weight=3)
        
        #Salvestusel tekkivate errorite kuvamise label
        self.viga_label = customtkinter.CTkLabel(self, text="", text_color="red")
        self.viga_label.grid(row=3, column=0, columnspan=6, pady=(0, 10))

        # Kuupäeva väli: tekstiväli + kalendrinupp kõrvuti ühes raamis
        kuupäev_frame = customtkinter.CTkFrame(self, fg_color="transparent")
        kuupäev_frame.grid(row=0, column=0, padx=(20, 0), pady=(20, 10), sticky="nsew")
        kuupäev_frame.grid_columnconfigure(0, weight=1)
        kuupäev_frame.grid_rowconfigure(0, weight=1)

        # Tekitab tekstiväljad (NB! master on kuupäev_frame, mitte self)
        self.kuupäev_entry = customtkinter.CTkEntry(kuupäev_frame, placeholder_text="Kuupäev")
        self.kuupäev_entry.insert(0, datetime.today().strftime('%Y-%m-%d'))
        self.kuupäev_entry.grid(row=0, column=0, sticky="nsew")
        self.kuupäev_entry.bind("<Double-Button-1>", lambda e: self.ava_kalender())

        # Nupp, mis avab Kuupäeva_valija akna
        self.kalender_nupp = customtkinter.CTkButton(kuupäev_frame, text="📅", width=30, command=self.ava_kalender)
        self.kalender_nupp.grid(row=0, column=1, padx=(4, 0), sticky="nsew")
        
        #Treeningu parameetrite sisendi väljad 
        self.harjutus_entry = customtkinter.CTkComboBox(self, values=treening.anna_harjutuste_nimed())
        self.harjutus_entry.set("")
        self.harjutus_entry.grid(row=0, column=1, padx=20, pady=(20, 10), sticky="nsew")

        self.raskus_entry = customtkinter.CTkEntry(self, placeholder_text="Raskus")
        self.raskus_entry.grid(row=0, column=2, padx=20, pady=(20, 10), sticky="nsew")

        self.kordused_entry = customtkinter.CTkEntry(self, placeholder_text="Kordused")
        self.kordused_entry.grid(row=0, column=3, padx=20, pady=(20, 10), sticky="nsew")

        self.seeriad_entry = customtkinter.CTkEntry(self, placeholder_text="Seeriad")
        self.seeriad_entry.grid(row=0, column=4, padx=20, pady=(20, 10), sticky="nsew")

        self.komentaar_entry = customtkinter.CTkEntry(self, placeholder_text="Lisa komentaar")
        self.komentaar_entry.grid(row=1, column=0, columnspan=5, padx=20, pady=(20, 10), sticky="nsew")
        
        #Iga klahvivajutusel kohustuslike tekstiväljade sees, jooksutab chech_input funktsiooni
        for entry in (self.kuupäev_entry, self.harjutus_entry, self.raskus_entry):
            entry.bind("<KeyRelease>", self.check_input)

        # Loob tühista nupu, see kutsub välja tühista_nupp_event(), kui vajutada
        self.tühista_nupp = customtkinter.CTkButton(self, text="Tühista", command=self.tühista_nupp_event, fg_color="#B5524F", hover_color="#8E3F3D")
        self.tühista_nupp.grid(row=0, column=5, padx=20, pady=10, sticky="nsew")
        
        # Loob tühista nupu, see kutsub välja salvesta_nupp_event(), kui vajutada
        self.salvesta_nupp = customtkinter.CTkButton(self, text="Salvesta", state="disabled",command=self.salvesta_nupp_event)
        self.salvesta_nupp.grid(row=1, column=5, padx=20, pady=10, sticky="nsew")
        
        # Loob tühista nupu, see kutsub välja kustuta_nupp_event, kui vajutada
        self.kustuta_nupp = customtkinter.CTkButton(self, text="Kustuta", command=self.kustuta_nupp_event, fg_color="#B5524F", hover_color="#8E3F3D")
        self.kustuta_nupp.grid(row=2, column=5, padx=20, pady=10, sticky="new")
        
        # Loob alamakna ajalugu, kuhu tekitame kõik varasemad harjutused ajaliselt uuemas järjekorras
        self.ajalugu_frame = Ajalugu_frame(self, label_text="Ajalugu", values=treening.treeningute_list)
        self.ajalugu_frame.grid(row=2, column=0, columnspan = 5, padx=20, pady=10, sticky="nsew")
        
        self.check_input()
        
    def salvesta_nupp_event(self):
        """Salvestab sisestatud treeningu ja uuendab ajalugu."""
        #tekitab kõigi tekstiväljade sisuga listi ja kutsub sellega välja lisa_treening funtsiooni
        väärtused = []
        for entry in (self.kuupäev_entry, self.harjutus_entry, self.raskus_entry, self.kordused_entry, self.seeriad_entry, self.komentaar_entry):
            väärtus = entry.get().strip()
            if väärtus == "" and entry in (self.kordused_entry, self.seeriad_entry):
                väärtus = "1"
            väärtused.append(väärtus)
            
        
        viga = treening.lisa_treening(*väärtused) #Kontrollib treening.py funktsiooniga kas tekib viga, kui ei teki siis salvestab ja tagastab ""
        #Kui tekib viga, kuvab seda viga_label-lis ja lõpetame funktsiooni
        if viga:
            self.viga_label.configure(text=viga)
            return
        #kui viga ei teki, kustutame veateate, uuendame ajaloo frame, puhastame tekstiväljad ja kutsub check_inputi, et salvestusenupu olekut uuendada
        self.viga_label.configure(text="")
        self.ajalugu_frame.uuenda(treening.treeningute_list)
        self.tühista_nupp_event()
        self.check_input()
        self.harjutus_entry.configure(values=treening.anna_harjutuste_nimed())
        
        
    def check_input(self, *args):
        """Lubab salvestusnuppu ainult siis vajutada, kui kõik kohustuslikud väljad on täidetud."""
        entries = (self.kuupäev_entry, self.harjutus_entry, self.raskus_entry)

        kõik_täidetud = all(entry.get().strip() != "" for entry in entries)
        self.salvesta_nupp.configure(state="normal" if kõik_täidetud else "disabled")
        
    def tühista_nupp_event(self):
        """Tühjendab sisestusväljad ja paneb kuupäevaks tänase päeva."""
        # Tühistab kõik tekstiväljad, kui nendesse on midagi kirjutatud
        for entry in (self.kuupäev_entry, self.raskus_entry,
                      self.kordused_entry, self.seeriad_entry, self.komentaar_entry):
            tekst = entry.get()
            if tekst and tekst != entry.cget("placeholder_text"):
                entry.delete(0, "end")
        self.harjutus_entry.set("")
        self.focus()
        self.check_input()
        self.kuupäev_entry.delete(0, "end")
        self.kuupäev_entry.insert(0, tänane_tekst())

    # Avab kalendriakna kuupäeva välja alla; valitud päev antakse edasi meetodile pane_kuupäev
    def ava_kalender(self):
        Kuupäeva_valija(self, self.kuupäev_entry.get(), self.kuupäev_entry, self.pane_kuupäev)

    # Kutsutakse kalendrist: kirjutab valitud kuupäeva väljale kujul PP.KK.AAAA
    def pane_kuupäev(self, päev):
        self.kuupäev_entry.delete(0, "end")
        self.kuupäev_entry.insert(0, päev.strftime("%d.%m.%Y"))
        self.check_input()
        
    def kustuta_nupp_event(self):
        """ Kustutab valitud checkboxidega harjutused, uuendab ajaloo frame, kustutab valiku harjutuse väljalt"""
        valitud = []
        for i, box in enumerate(self.ajalugu_frame.checkboxes):
            if box.get() == 1:
                valitud.append(i)
        for i in reversed(valitud):
            treening.kustuta_treening(i)
        self.ajalugu_frame.uuenda(treening.treeningute_list)
        self.harjutus_entry.configure(values=treening.anna_harjutuste_nimed())
            
        
class Ajalugu_frame(customtkinter.CTkScrollableFrame): # CTkScrollableFrame Lisab scrollbari ja laseb elementidel minna framest välja
    """Kerimisalaga nimekiri treeningutest, millest igaühel on märkeruut."""
    def __init__(self, master, label_text, values):
        super().__init__(master, label_text=label_text)
        self.configure(fg_color="#021024")
        # Ajaloo klassi frame ülesehitus - üks suur veerg, kus sees on checkboxide loend
        self.grid_columnconfigure(0, weight=1)
        self.checkboxes = []
        
        for value in values:  # Tekitab checkboxi igale loendis olevale elemendile
            self.add_checkbox(value)

    def add_checkbox(self, value):
        """Tekitab checkboxi, mis kuvab sisseantud sõnastikku ilusalt, kutsudes iga elemendi eraldi välja"""
        tekst = (f"{value['kuupäev']}  {value['harjutus']}  "
                 f"{value['raskus']} kg  {value['kordused']}x{value['seeriad']}")
        if value["kommentaar"]:
            tekst += f" - {value["kommentaar"]}"
        checkbox = customtkinter.CTkCheckBox(self, text=tekst)
        checkbox.grid(row=len(self.checkboxes), column=0, padx=10, pady=(10, 0), sticky="w") 
        self.checkboxes.append(checkbox) # Lisab loendisse
    
    def uuenda(self, values):
        """Hävitab kõik elemendid listis ja loob uuesti add_checkbox() fuktsiooniga"""
        for checkbox in self.checkboxes:
            checkbox.destroy()
        self.checkboxes.clear()
        for value in values:
            self.add_checkbox(value)
        
        
#------------------------------------
#Statistika frame
#------------------------------------
        
class Statistika_frame(customtkinter.CTkFrame):
    """Statistika leht, mis joonistab treeningute ja harjumuste graafikuid."""
    def __init__(self, parent, controller):
        """Loob valikuriba nuppudega ja matplotlibi graafikuala."""
        super().__init__(parent)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1) # üks veerg
        self.grid_rowconfigure(1, weight=1) # 2 rida

        # Tekitab ülemise valikuriba esimesse ritta
        riba = customtkinter.CTkFrame(self, fg_color="transparent")
        riba.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        # Tekitab dropdown menüü, algväärtusega "-"
        self.harjutus_valik = customtkinter.CTkOptionMenu(riba, values=["-"], text_color="#5483B3")
        self.harjutus_valik.grid(row=0, column=0, padx=(0, 10))
        
        # Tekitab nupu, mis kutsub välja näita_raskus funktsiooni
        self.raskus_nupp = customtkinter.CTkButton(riba, text="Raskus", width=100,
                                                   command=self.näita_raskus)
        self.raskus_nupp.grid(row=0, column=1, padx=5)
        # Tekitab nupu, mis kutsub välja näita_nädalaid funktsiooni
        self.nädalad_nupp = customtkinter.CTkButton(riba, text="Nädalad", width=100,
                                                    command=self.näita_nädalaid)
        self.nädalad_nupp.grid(row=0, column=2, padx=5)
        # Tekitab nupu, mis kutsub välja näita_harjumusi funktsiooni
        self.harjumused_nupp = customtkinter.CTkButton(riba, text="Harjumused", width=100,
                                                       command=self.näita_harjumusi)
        self.harjumused_nupp.grid(row=0, column=3, padx=5)
        # Tekitab nupu, mis kutsub välja näita_arengut funktsiooni
        self.areng_nupp = customtkinter.CTkButton(riba, text="Areng", width=100,
                                                  command=self.näita_arengut)
        self.areng_nupp.grid(row=0, column=4, padx=5)

        # Loon charti ekraani
        self.fig = Figure(figsize=(5, 4), dpi=100) # Tekitab algse ekraani tollides, annab iga tolli väärtuseks 100 pikslit
        self.ax = self.fig.add_subplot(111) # Lisab joonistusala, 111 - 1 rida, 1 veerg, esimene ala
        self.canvas = FigureCanvasTkAgg(self.fig, master=self) # Ühendab matplotlibi paberilehe tkinteri aknaga.
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=20, pady=10) # Tekitab sellest widgeti

        # Veateate tekstiriba
        self.teade_label = customtkinter.CTkLabel(self, text="", text_color="red")
        self.teade_label.grid(row=2, column=0, pady=(0, 10))

    def tkraise(self):
        """Uuendab harjutuste rippmenüü ja toob lehe nähtavale."""
        # Koostame listi kõikidest harjutuste nimedest
        harjutused = []
        for üks_treening in treening.anna_treeningud():
            if üks_treening["harjutus"] not in harjutused:
                harjutused.append(üks_treening["harjutus"])

        # Kui harjutusi pole, näitame ainult "-"
        if len(harjutused) == 0:
            harjutused = ["-"]

        # Uuendame rippmenüü valikud
        self.harjutus_valik.configure(values=harjutused)

        # Kui praegu valitud harjutust enam listis pole, valime esimese
        if self.harjutus_valik.get() not in harjutused:
            self.harjutus_valik.set(harjutused[0])

        # Toome frame nähtavale
        super().tkraise()

    # Valikuriba funktsioonid
    def näita_raskus(self):
        """Joonistab rippmenüüst valitud harjutuse raskuse arengu."""
        self.joonista(statistika2.näita_raskuse_graafikut, self.harjutus_valik.get())
        
    def näita_nädalaid(self):
        """Joonistab treeningupäevade arvu nädalate kaupa."""
        self.joonista(statistika2.näita_nädalate_graafikut)

    def näita_harjumusi(self):
        """Joonistab harjumuste täitmise protsendi viimase 30 päeva kohta."""
        self.joonista(statistika2.näita_harjumuste_graafikut)

    def näita_arengut(self):
        """Joonistab üldine arengu."""
        self.joonista(statistika2.näita_üldise_arengu_graafikut)
    
    # Kustutab vana graafiku ja joonistab uue
    def joonista(self, funktsioon, *args):
        """Kustutab eelmine graafiku ja joonistab valitud graafikufunktsiooniga uue."""
        self.ax.clear() # Kustutame eelmise graafiku
            # Käivitame valitud graafikufunktsiooni ja anname talle joonistusala (self.ax).
            # Funktsioon joonistab sinna ja tagastab "" (kõik OK) või veateate teksti.
        teade = funktsioon(self.ax, *args)
        self.teade_label.configure(text=teade) # Väljastab veateate, kui on
        if not teade:
            self.fig.tight_layout() # Sätib graafiku layouti, et see ei jääks äärte taha
        self.canvas.draw() # Joonistab uue canvase



app = App()
app.mainloop()