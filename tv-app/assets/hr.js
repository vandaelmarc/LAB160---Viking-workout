(function(){
if(LTV.hr)return;
// Hartslag: de APK praat zelf met de meter en geeft de waarden hier door.
var HM={nl:{scan:"Zoeken naar je hartslagmeter…",on:"Verbonden",off:"Verbinding weg, opnieuw zoeken…",notfound:"Geen hartslagmeter gevonden. Staat HeartCast open en aan het uitzenden?",nobt:"Zet Bluetooth aan in de instellingen van je toestel.",noloc:"Zet Locatie aan in de instellingen van je toestel. Android eist dat om Bluetooth-toestellen te zoeken.",noperm:"Zonder toestemming kan de app niet naar je hartslagmeter zoeken.",fail:"Zoeken mislukt. Probeer opnieuw."},
en:{scan:"Looking for your heart rate monitor…",on:"Connected",off:"Connection lost, searching…",notfound:"No heart rate monitor found. Is it on and broadcasting?",nobt:"Turn on Bluetooth in your device settings.",noloc:"Turn on Location in your device settings. Android requires it to find Bluetooth devices.",noperm:"Without permission the app can't look for your monitor.",fail:"Search failed. Try again."},
fr:{scan:"Recherche du capteur cardiaque…",on:"Connecté",off:"Connexion perdue, nouvelle recherche…",notfound:"Aucun capteur trouvé. Est-il allumé et en diffusion ?",nobt:"Active le Bluetooth dans les réglages de ton appareil.",noloc:"Active la localisation dans les réglages de ton appareil. Android l'exige pour trouver des appareils Bluetooth.",noperm:"Sans autorisation, l'app ne peut pas chercher ton capteur.",fail:"Échec de la recherche. Réessaie."},
de:{scan:"Suche nach deinem Pulsmesser…",on:"Verbunden",off:"Verbindung weg, suche erneut…",notfound:"Kein Pulsmesser gefunden. Ist er an und sendet?",nobt:"Schalte Bluetooth in den Geräteeinstellungen ein.",noloc:"Schalte den Standort in den Geräteeinstellungen ein. Android verlangt das für die Bluetooth-Suche.",noperm:"Ohne Erlaubnis kann die App deinen Pulsmesser nicht suchen.",fail:"Suche fehlgeschlagen. Versuch es erneut."}};
function native(c){fetch("/__tv/hr/"+c).catch(function(){})}
function keep(v){try{v?localStorage.setItem("lab160.tvhr","1"):localStorage.removeItem("lab160.tvhr")}catch(e){}}
window.hrConnect=function(){LTV.hr("scan","");native("start")};
LTV.hr=function(st,name){
 if(st==="on"){HR.dev={name:name,gatt:{connected:true,disconnect:function(){keep(false);native("stop")}}};keep(true)}
 else{HR.cur=null;if(st!=="off"&&st!=="scan"||!HR.dev)HR.dev=null}
 document.getElementById("hrmsg").textContent=HM[lang][st]+(name?": "+name:"");hrUi();
 if(W.on&&(st==="on"||st==="off"))LTV.say(HM[lang][st])};
LTV.bpm=function(n){hrSet(n)};
try{if(localStorage.getItem("lab160.tvhr"))hrConnect()}catch(e){}
})();
