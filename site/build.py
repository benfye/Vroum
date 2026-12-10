import json, base64, os, re
ICI=os.path.dirname(os.path.abspath(__file__))
GBP=1.17; ANNEE=2026
# Marché français : prix de revente réaliste d'un exemplaire sain, volant à gauche (sources ci-dessous)
MARCHE={
 'prelude':(8500,'Classic Trader, médiane des annonces Prelude 1987-2001'),
 '190e':(8000,'Capcar : 190 E 2.0 entre 8 000 et 12 000 € en bon état'),
 '190d':(7000,'Capcar : 190 diesel souvent 6 000 à 12 000 € si saine'),
 '190d25':(8500,'Capcar : 190 D 2.5 entre 8 000 et 12 000 € en bon état'),
 'mx5na':(7500,'Capcar : MX-5 NA correcte entre 6 000 et 9 000 €'),
 'mx5nb':(5000,'estimation sans source (NB moins recherchée que la NA)'),
 'mr2':(9500,'Classic Trader, médiane 10 500 € des SW20 en Europe'),
 'e30':(9000,'estimation prudente, 318i sans source française chiffrée'),
 'supra':(12000,'estimation : Supra MK3 turbo à gauche vendues 25 000 à 28 000 € (Car & Classic, Italie), une 3.0i auto vaut bien moins'),
 'celica':(9000,'estimation prudente : Celica ST162 de 1987 en vente 12 500 € à Pau (Car & Classic), une AT160 1.6 vaut moins'),
 'corolla':(6000,'estimation sans source française chiffrée (KE70 anglaise à 8 995 £ sur Car & Classic)'),
 'civic':(6000,'estimation sans source française chiffrée (Civic 1re génération rare en France)'),
 '350z':(15500,'Car & Classic : 350Z volant à gauche en vente en France dès 15 500 €'),
}
# Source unique des repères : quand vroum_lib a un repère calé sur des ventes réelles de la version de base,
# vendues en France ou en Europe à conduite à gauche, il remplace la valeur ci-dessus (data/ventes/ventes.csv).
import sys
sys.path.insert(0,os.path.dirname(ICI))
from vroum_lib.config import charger_fiches
FICHE={'prelude':'honda-prelude','190e':'mercedes-190','mx5na':'mazda-mx5-na','mr2':'toyota-mr2-sw20','e30':'bmw-e30'}
_rep={f['id']:f['prix_repere'] for f in charger_fiches()}
for _k,_id in FICHE.items():
    _r=_rep.get(_id)
    if _r and not _r['melange'] and _r['niveau']!='dont Royaume-Uni':
        MARCHE[_k]=(_r['valeur'],f"Vroum : {_r['note']}, voir data/ventes/ventes.csv")
PROV={'prelude':2000,'190e':2000,'190d':2000,'190d25':2000,'mx5na':1500,'mx5nb':1500,'mr2':2000,'e30':2500,'350z':2000,'supra':3000,'celica':2500,'corolla':1500,'civic':1500}
NOM={'prelude':'Honda Prelude','190e':'Mercedes 190','190d':'Mercedes 190','190d25':'Mercedes 190','mx5na':'Mazda MX-5','mx5nb':'Mazda MX-5','mr2':'Toyota MR2','e30':'BMW E30','350z':'Nissan 350Z','supra':'Toyota Supra','celica':'Toyota Celica','corolla':'Toyota Corolla','civic':'Honda Civic'}
RES={'prelude':["courroie de distribution et d'équilibrage si pas de facture récente","4WS : crémaillère arrière qui fuit ou grippe","rouille des arches arrière et bas de caisse"],
 '190e':["rouille des points de levage avant et des ailes arrière","jeu de direction (biellettes, boîtier)","tendeur et guides de chaîne, injection à chaud"],
 '190d':["rouille des points de levage avant et des ailes arrière","jeu de direction (biellettes, boîtier)","entretien complet en retard (freins, silentblocs)"],
 '190d25':["rouille des points de levage avant et des ailes arrière","jeu de direction (biellettes, boîtier)","joint de culasse, entretien en retard"],
 'mx5na':["rouille des bas de caisse et des arches arrière","capote ou lunette arrière à changer","poulie de vilebrequin sur les 1.6 jusqu'à mi-1991"],
 'mx5nb':["rouille des longerons avant et bas de caisse","capote","entretien en retard"],
 'mr2':["rouille des arches arrière et bas de caisse","toit en T qui fuit","boîte et embrayage fatigués"],
 'e30':["courroie de distribution (tous les 4 ans environ)","rouille des arches, bas de caisse, baie de pare-brise","silentblocs du train arrière"],
 'supra':["joint de culasse du 7M-GE (point faible connu)","boîte auto et carrosserie à reprendre","rouille du bas de caisse et du hayon"],
 'celica':["rouille des passages de roue et bas de caisse","joints et durites après des années à l'arrêt","freins et pneus"],
 'corolla':["rouille superficielle et peinture","ciel de toit et sellerie","entretien complet après immobilisation"],
 'civic':["rouille (carrosserie d'origine)","boîte Hondamatic et carburateur","pièces rares en France"],
 '350z':["embrayage et volant moteur","consommation d'huile du V6 VQ35","rouille légère des arches et du berceau (voitures UK salées)"]}
VERIF={'prelude':'4WS : direction arrière et rouille des passages de roue','190e':'rouille des cric et du plancher, chaîne de distribution','190d':'rouille des points de cric, démarrage à froid','190d25':'rouille des points de cric, joint de culasse','mx5na':'rouille des bas de caisse et capote','mx5nb':'rouille des longerons avant','mr2':'rouille du bas de caisse et état de la boîte','e30':'rouille des ailes et du plancher, joint de culasse','supra':'joint de culasse (fumée blanche, niveau de liquide), rouille','celica':'rouille et état du moteur 4A-GE après arrêt','corolla':'rouille du plancher, papiers hongrois','civic':'rouille, papiers et historique','350z':"niveau d'huile, embrayage, capote électrique"}

def cle(t):
    t=t.lower().replace('é','e')
    if 'prelude' in t: return 'prelude'
    if 'mx' in t and '5' in t: return 'mx5nb' if (' nb' in t or 'mk2' in t or 'evolution' in t) else 'mx5na'
    if 'mr2' in t: return 'mr2'
    if 'e30' in t: return 'e30'
    if '350z' in t: return '350z'
    if 'supra' in t: return 'supra'
    if 'celica' in t: return 'celica'
    if 'corolla' in t: return 'corolla'
    if 'civic' in t: return 'civic'
    if '190' in t:
        if re.search(r'\bd\b|diesel',t): return '190d25' if '2.5' in t else '190d'
        return '190e'
def km_de(s):
    m=re.search(r'([\d,]+)\s*(miles|km|kilometres)',s)
    if not m: return None
    v=int(m.group(1).replace(',',''));return round(v*1.609) if m.group(2)=='miles' else v

def calc(a):
    k=cle(a['titre']); ref,src=MARCHE[k]
    pe=a['prix']*(GBP if a['devise']=='GBP' else 1)
    rhd='RHD' in a['spec']; auto='Automatic' in a['spec']; km=km_de(a['spec'])
    an=a.get('annee') or int(re.search(r'(19|20)\d\d',a['titre']).group(0))
    pays=a['pays']; R=[]
    rev=ref
    if rhd: rev*=0.75; R.append(('-','Volant à droite : environ 25 % de moins à la revente en France'))
    if km and km>250000: rev*=0.85; R.append(('-',f'{km//1000} 000 km : kilométrage très élevé'))
    elif km and km<100000: rev*=1.08; R.append(('+',f'{km//1000} 000 km seulement'))
    if not km: R.append(('!','Kilométrage non indiqué'))
    for p in a.get('plus',[]): R.append(('+',p))
    for p in a.get('moins',[]): R.append(('-',p))
    if auto and k in('prelude','mx5na','mx5nb','mr2','e30'): rev*=0.9; R.append(('-','Boîte auto : moins recherchée sur ce modèle'))
    transport={'FR':250,'GB':1200}.get(pays,1500)
    coll=ANNEE-an>=30
    f0=lambda x:f"{round(x):,}".replace(',','\u00a0')+'\u00a0€'
    E=[]
    if pays=='FR': taxes=0
    elif pays=='GB':
        if coll: taxes=0.055*(pe+transport); R.append(('+',"Plus de 30 ans : import en collection à 5,5 %"))
        else: taxes=0.32*(pe+transport); R.append(('-',"Moins de 30 ans : environ 32 % de taxes d'import"))
        E=[("Acheter et récupérer les papiers","Carte grise anglaise (V5C) originale, facture, et si possible le certificat de conformité (COC).",None),
           ("Ramener la voiture","Camion porte-voiture et ferry, ou par la route avec une assurance temporaire.",transport),
           ("Dédouaner","Au bureau de douane, avec la voiture. "+("Taux collection de 5,5 % (30 ans et plus, état d'origine)." if coll else "10 % de droits de douane puis 20 % de TVA, environ 32 % en tout.")+" Tu repars avec le certificat 846A.",taxes),
           (("Attestation FFVE","Demandée à la fédération des véhicules d'époque, 4 à 6 semaines. Elle remplace l'homologation.",75) if coll else ("Homologation","Certificat de conformité européen (e-COC) à demander au constructeur. Sans lui, réception à titre isolé, bien plus chère.",250)),
           ("Adapter au volant à droite","Phares réglés pour la conduite à droite, compteur en km si besoin.",300 if rhd else None),
           ("Contrôle technique français","Le contrôle anglais (MOT) n'est plus accepté depuis le Brexit.",None),
           ("Carte grise","Plaque provisoire WW, puis carte grise "+("collection" if coll else "normale")+" sur le site de l'ANTS, 3 à 6 semaines.",350)]
    else:
        taxes=0
        E=[("Acheter et récupérer les papiers","Carte grise étrangère, facture, certificat de conformité si possible.",None),
           ("Ramener la voiture","Camion porte-voiture.",transport),
           ("Quitus fiscal","Gratuit, au centre des impôts : pas de douane dans l'Union européenne.",None),
           (("Attestation FFVE","Pour la carte grise collection, 4 à 6 semaines.",75) if coll else ("Homologation","Certificat de conformité européen (e-COC).",250)),
           ("Contrôle technique français",None,None),
           ("Carte grise","Sur le site de l'ANTS, 3 à 6 semaines.",350)]
    ffve=next((c for t,_,c in E if t in('Attestation FFVE','Homologation')),0) or 0
    E=[(t,d,c) for t,d,c in E if not (t=='Adapter au volant à droite' and c is None)]
    cout=pe+transport+taxes+350+(300 if rhd else 0)+ffve
    ben=rev-cout
    ecart=(pe-ref)/ref*100
    R.insert(0,('+' if ecart<-20 else '-' if ecart>0 else '=',f"Prix d'achat {abs(round(ecart))} % {'sous' if ecart<0 else 'au-dessus du'} le marché français ({round(ref):,} €)".replace(',',' ').replace('au-dessus du le','au-dessus du')))
    pv=a.get('prov',PROV[k]); net=ben-pv
    v='a-creuser' if net>=0 else 'neutre' if ben>=0 else 'trop-cher'
    f=lambda x:('−' if x<0 else '')+f"{abs(round(x)):,}".replace(',','\u00a0')
    if net>=0: ph=f"Rendue en France pour {f(cout)} €, revendable vers {f(rev)} € : bénéfice même en gardant {f(pv)} € de côté par précaution."
    elif ben>=0: ph=f"Bénéfice possible si le contrôle technique ne révèle rien. S'il faut réparer, la marge peut disparaître."
    else: ph=f"Rendue en France elle coûte {f(cout)} €, plus que ce qu'elle vaut ici ({f(rev)} €)."
    photo=None
    p=os.path.join(ICI,'photos',a['id']+'.jpg')
    if os.path.exists(p): photo='data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
    return dict(id=a['id'],modele=NOM[k],titre=a['titre'],annee=an,km=km,pays=pays,lieu=a['lieu'],prix=a['prix'],devise=a['devise'],
        prix_eur=round(pe),cout=round(cout),revente=round(rev),marge=round(ben),marche=ref,source=src,verdict=v,phrase=ph,raisons=R,
        verifier=[VERIF[k]],url=a['url'],volant='droite' if rhd else 'gauche',photo=photo,
        travaux=pv,reserve=RES[k],connus=a.get('travaux_connus') or "L'annonce ne signale aucun travaux.",net=round(ben-pv),frais=dict(transport=transport,taxes=round(taxes),immat=350+(300 if rhd else 0)+ffve),
        etapes=[[t,d,round(c) if c else None] for t,d,c in E],
        imp=(None if not E else ((f"Oui, l'import est couvert : il reste {f0(ben)} une fois la voiture immatriculée en France"+("." if ben>=pv else f", mais peu de marge si le contrôle technique demande des réparations.")) if ben>=0 else f"Non, l'import ne couvre pas : la voiture coûte {f0(-ben)} de plus que ce qu'elle vaut en France.")))

L=[json.loads(l) for l in open(os.path.join(ICI,'listings.jsonl')) if l.strip()]
# annonces V2 sous 9 000 € qui ne sont pas déjà dans la liste
v2=json.load(open(os.path.join(ICI,'data_v2.json'))); seen={a['url'].split('/')[-1] for a in L}
for d in v2:
    cid=d['url'].rstrip('/').split('/')[-1]
    if cid in seen or d['prix_eur']>9000 or d['annee'] is None: continue
    sp=('RHD' if d['volant']=='droite' else 'LHD')+(f" · {d['km']} km" if d.get('km') else '')
    L.append(dict(id=cid,url=d['url'],titre=d['titre'],spec=sp,prix=d['prix'],devise=d['devise'],lieu=d.get('lieu',''),pays=d['pays'] if d['pays']!='autre' else 'autre',annee=d['annee']))
    seen.add(cid)
out=[calc(a) for a in L]
out=[o for o in out if o['prix_eur']<=9000]
out.sort(key=lambda o:-o['marge'])
json.dump(out,open(os.path.join(ICI,'data.json'),'w'),ensure_ascii=False)
for o in out: print(f"{o['marge']:>7} {o['prix_eur']:>6} {o['revente']:>6} {o['modele']:15} {o['titre'][:38]:38} {o['pays']} {'P' if o['photo'] else '-'}")
print(len(out), 'sous 9000')
p=open(os.path.join(ICI,'page.html')).read()
open(os.path.join(ICI,'index.html'),'w').write(p.replace('__DATA__',json.dumps(out,ensure_ascii=False)).replace('__MAJ__','10 décembre 2026'))
