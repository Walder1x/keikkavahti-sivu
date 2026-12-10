"""Tekee kieliversiot (en, sv, et) suomenkielisestä index.html:stä.

Aja aina kun suomenkielistä sivua muutetaan:  python3 tools/build_i18n.py
Jokaisen suomenkielisen tekstin pitää löytyä sivulta, muuten skripti pysähtyy,
jolloin näkee heti mikä käännös pitää päivittää.
Keikkalista (const D) kopioidaan sellaisenaan; taustapalvelu päivittää sen
myöhemmin kaikkiin kieliversioihin.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "sv", "et"]

# (suomi, englanti, ruotsi, viro)
T = [
 # --- head ---
 ('<html lang="fi">', '<html lang="en">', '<html lang="sv">', '<html lang="et">'),
 ('<title>Keikkavahti – julkiset urakat ja tarjouspyynnöt sähkö-, LVI- ja rakennusyrityksille</title>',
  '<title>Keikkavahti – Finnish public contracts and calls for tenders for electrical, HVAC and construction companies</title>',
  '<title>Keikkavahti – offentliga entreprenader och anbudsförfrågningar i Finland för el-, VVS- och byggföretag</title>',
  '<title>Keikkavahti – Soome avalikud hanked ja hankekutsed elektri-, KVVK- ja ehitusettevõtetele</title>'),
 ('content="Keikkavahti löytää julkiset urakat ja tarjouspyynnöt Hilmasta ja lähettää ne sähkö-, LVI-, rakennus- ja maanrakennusyrityksille reaaliajassa arkisin klo 5–18 ja aamuviestinä klo 4. Valitse ala ja maakunta, ei välityspalkkioita."',
  'content="Keikkavahti finds Finnish public contracts and calls for tenders in Hilma and sends them to electrical, HVAC, construction and groundworks companies in real time on weekdays 5 am–6 pm and as a morning message at 4 am. Choose your trade and region, no commission."',
  'content="Keikkavahti hittar offentliga entreprenader och anbudsförfrågningar i Hilma och skickar dem till el-, VVS-, bygg- och markföretag i realtid vardagar kl. 5–18 och som morgonmeddelande kl. 4. Välj bransch och landskap, inga förmedlingsavgifter."',
  'content="Keikkavahti leiab Soome riigihangete kanalist Hilma avalikud hanked ja saadab need elektri-, KVVK-, ehitus- ja pinnasetööde ettevõtetele reaalajas tööpäeviti kell 5–18 ning hommikusõnumina kell 4. Vali valdkond ja maakond, vahendustasu pole."'),
 ('<link rel="canonical" href="https://keikkavahti.fi/">', '<link rel="canonical" href="https://keikkavahti.fi/en/">', '<link rel="canonical" href="https://keikkavahti.fi/sv/">', '<link rel="canonical" href="https://keikkavahti.fi/et/">'),
 ('<meta property="og:url" content="https://keikkavahti.fi/">', '<meta property="og:url" content="https://keikkavahti.fi/en/">', '<meta property="og:url" content="https://keikkavahti.fi/sv/">', '<meta property="og:url" content="https://keikkavahti.fi/et/">'),
 ('content="fi_FI"', 'content="en_GB"', 'content="sv_FI"', 'content="et_EE"'),
 ('content="Keikkavahti – uudet julkiset urakat ja tarjouspyynnöt heti sähköpostiisi"',
  'content="Keikkavahti – new Finnish public contracts and calls for tenders straight to your inbox"',
  'content="Keikkavahti – nya offentliga entreprenader och anbudsförfrågningar direkt till din e-post"',
  'content="Keikkavahti – uued avalikud hanked ja hankekutsed otse sinu e-posti"'),
 # --- kielivalikko ---
 ('aria-label="Kieli"', 'aria-label="Language"', 'aria-label="Språk"', 'aria-label="Keel"'),
 ('<option value="/" selected>', '<option value="/">', '<option value="/">', '<option value="/">'),
 ('<option value="/en/">', '<option value="/en/" selected>', '<option value="/en/">', '<option value="/en/">'),
 ('<option value="/sv/">', '<option value="/sv/">', '<option value="/sv/" selected>', '<option value="/sv/">'),
 ('<option value="/et/">', '<option value="/et/">', '<option value="/et/">', '<option value="/et/" selected>'),
 # --- nav ---
 ('<a href="#keikat">Keikat</a>', '<a href="#keikat">Jobs</a>', '<a href="#keikat">Uppdrag</a>', '<a href="#keikat">Tööd</a>'),
 ('<a href="#hinnat">Hinnat</a>', '<a href="#hinnat">Pricing</a>', '<a href="#hinnat">Priser</a>', '<a href="#hinnat">Hinnad</a>'),
 ('<a href="#kysymykset">Kysymykset</a>', '<a href="#kysymykset">FAQ</a>', '<a href="#kysymykset">Frågor</a>', '<a href="#kysymykset">KKK</a>'),
 ('hidden>Taloyhtiöille</a>', 'hidden>For housing companies</a>', 'hidden>För bostadsbolag</a>', 'hidden>Korteühistutele</a>'),
 ('<a href="#yhteys">Yhteystiedot</a>', '<a href="#yhteys">Contact</a>', '<a href="#yhteys">Kontakt</a>', '<a href="#yhteys">Kontakt</a>'),
 ('<a class="cta" href="#tilaa">Tilaa</a>', '<a class="cta" href="#tilaa">Subscribe</a>', '<a class="cta" href="#tilaa">Beställ</a>', '<a class="cta" href="#tilaa">Telli</a>'),
 # --- hero ---
 ('⚡ Uudet keikat reaaliajassa klo 5–18', '⚡ New jobs in real time 5 am–6 pm', '⚡ Nya uppdrag i realtid kl. 5–18', '⚡ Uued tööd reaalajas kell 5–18'),
 ('🎉 Uusille asiakkaille 3 kk -50 %', '🎉 New customers: 3 months -50 %', '🎉 Nya kunder: 3 mån -50 %', '🎉 Uutele klientidele 3 kuud -50 %'),
 ('<h1>Julkiset urakat ja keikat heti puhelimeesi</h1>', '<h1>Public contracts and jobs straight to your phone</h1>', '<h1>Offentliga entreprenader och uppdrag direkt till din telefon</h1>', '<h1>Avalikud hanked ja tööd otse sinu telefoni</h1>'),
 ('Keikkavahti seuraa kuntien ja valtion tarjouspyyntöjä ja lähettää uudet keikat suoraan sinulle reaaliajassa arkisin klo 5–18, vain sinun alasi ja alueesi. Aamuviesti klo 4 kokoaa yön aikana tulleet. Ei turhaa selaamista, ei välityspalkkioita.',
  'Keikkavahti monitors calls for tenders from Finnish municipalities and the state and sends new jobs straight to you in real time on weekdays 5 am–6 pm (Finnish time), only for your trade and region. A morning message at 4 am collects the ones that came in overnight. No endless browsing, no commission. The tender notices are in Finnish.',
  'Keikkavahti bevakar anbudsförfrågningar från finländska kommuner och staten och skickar nya uppdrag direkt till dig i realtid vardagar kl. 5–18 (finsk tid), bara för din bransch och region. Ett morgonmeddelande kl. 4 samlar det som kommit under natten. Inget onödigt letande, inga förmedlingsavgifter. Upphandlingsannonserna är på finska.',
  'Keikkavahti jälgib Soome omavalitsuste ja riigi hankekutseid ning saadab uued tööd tööpäeviti kell 5–18 reaalajas otse sulle, ainult sinu valdkonnas ja piirkonnas. Hommikusõnum kell 4 koondab öösel lisandunud tööd. Ei mingit asjatut sirvimist ega vahendustasu. Hanketeated on soome keeles.'),
 ('Kokeile: mikä on alasi?', 'Try it: what is your trade?', 'Testa: vilken är din bransch?', 'Proovi: mis on sinu valdkond?'),
 ('>Ja alueesi?<', '>And your region?<', '>Och din region?<', '>Ja sinu piirkond?<'),
 ('Tilaa Keikkavahti', 'Subscribe to Keikkavahti', 'Beställ Keikkavahti', 'Telli Keikkavahti'),
 ('aria-label="Esimerkki: Keikkavahdin reaaliaikainen ilmoitus ja aamuviesti puhelimen lukitusnäytöllä"',
  'aria-label="Example: a Keikkavahti real-time notification and morning message on a phone lock screen"',
  'aria-label="Exempel: Keikkavahtis realtidsavisering och morgonmeddelande på telefonens låsskärm"',
  'aria-label="Näide: Keikkavahti reaalajas teavitus ja hommikusõnum telefoni lukustuskuval"'),
 # --- alat ---
 ('<h2>Neljä alaa, yksi vahti</h2>', '<h2>Four trades, one watchdog</h2>', '<h2>Fyra branscher, en bevakare</h2>', '<h2>Neli valdkonda, üks valvur</h2>'),
 ('Valitse oma alasi, niin näet sen keikat. Vahti seuraa niitä puolestasi koko päivän.', 'Pick your trade to see its jobs. The watchdog follows them for you all day.', 'Välj din bransch så ser du dess uppdrag. Bevakaren följer dem åt dig hela dagen.', 'Vali oma valdkond ja näed selle töid. Valvur jälgib neid sinu eest terve päeva.'),
 ('alt="Sähköasentaja kypärä päässä työssä"', 'alt="Electrician at work wearing a helmet"', 'alt="Elektriker med hjälm i arbete"', 'alt="Kiivriga elektrik tööl"'),
 ('<b>Sähkö</b>Sähköurakat, valaistus, keskukset, automaatio', '<b>Electrical</b>Electrical contracts, lighting, switchboards, automation', '<b>El</b>Elentreprenader, belysning, elcentraler, automation', '<b>Elekter</b>Elektritööd, valgustus, jaotuskilbid, automaatika'),
 ('alt="Putkiasentaja korjaa putkea"', 'alt="Plumber repairing a pipe"', 'alt="Rörmokare reparerar ett rör"', 'alt="Torulukksepp parandab toru"'),
 ('<b>LVI</b>Putki-, lämmitys-, ilmanvaihto- ja vesityöt', '<b>HVAC</b>Plumbing, heating, ventilation and water works', '<b>VVS</b>Rör-, värme-, ventilations- och vattenarbeten', '<b>KVVK</b>Toru-, kütte-, ventilatsiooni- ja veetööd'),
 ('alt="Rakennusmies sahaa puutavaraa työmaalla"', 'alt="Builder sawing timber on site"', 'alt="Byggarbetare sågar virke på bygget"', 'alt="Ehitaja saeb ehitusplatsil puitu"'),
 ('<b>Rakennus</b>Talonrakennus, korjaukset ja saneeraukset', '<b>Construction</b>Building construction, repairs and renovations', '<b>Bygg</b>Husbyggnad, reparationer och renoveringar', '<b>Ehitus</b>Hoonete ehitus, remont ja renoveerimine'),
 ('alt="Keltainen kaivinkone työmaalla"', 'alt="Yellow excavator on a site"', 'alt="Gul grävmaskin på bygget"', 'alt="Kollane ekskavaator ehitusplatsil"'),
 ('<b>Maanrakennus</b>Kaivuut, kadut, kunnallistekniikka ja infra', '<b>Groundworks</b>Excavation, streets, municipal engineering and infrastructure', '<b>Mark</b>Grävning, gator, kommunalteknik och infrastruktur', '<b>Pinnasetööd</b>Kaevetööd, tänavad, tehnovõrgud ja taristu'),
 # --- keikat ---
 ('<h2 id="listTitle">Keikat</h2>', '<h2 id="listTitle">Jobs</h2>', '<h2 id="listTitle">Uppdrag</h2>', '<h2 id="listTitle">Tööd</h2>'),
 ('Oikeita, auki olevia julkisia tarjouspyyntöjä ja urakoita Hilmasta: sähköurakoita, LVI-urakoita, rakennus- ja saneerausurakoita sekä maanrakennustöitä kunnilta, kaupungeilta, hyvinvointialueilta ja vuokrataloyhtiöiltä. Julkaistu viimeisen viikon aikana. Yhden näet tässä kokonaan. Tilaajana näet kaikki, ja linkki vie suoraan ilmoitukseen, josta löytyvät tarjouspyyntö ja tilaajan yhteystiedot.',
  'Real, open public calls for tenders and contracts from Hilma, Finland\'s public procurement channel: electrical, HVAC, construction and renovation contracts as well as groundworks from municipalities, cities, wellbeing services counties and rental housing companies. Published within the last week. You can see one of them here in full. As a subscriber you see all of them, and the link takes you straight to the notice with the call for tenders and the buyer\'s contact details. The notices are in Finnish.',
  'Riktiga, öppna offentliga anbudsförfrågningar och entreprenader från Hilma, Finlands kanal för offentlig upphandling: el-, VVS-, bygg- och renoveringsentreprenader samt markarbeten från kommuner, städer, välfärdsområden och hyresbostadsbolag. Publicerade under den senaste veckan. En av dem ser du här i sin helhet. Som prenumerant ser du alla, och länken leder direkt till annonsen med anbudsförfrågan och beställarens kontaktuppgifter. Annonserna är på finska.',
  'Päris, avatud riigihanked ja töövõtud Soome riigihangete kanalist Hilma: elektri-, KVVK-, ehitus- ja renoveerimistööd ning pinnasetööd omavalitsustelt, linnadelt, heaoluregioonidelt ja üürimajade ettevõtetelt. Avaldatud viimase nädala jooksul. Ühte neist näed siin täielikult. Tellijana näed kõiki ja link viib otse teatele, kus on hankekutse ja tellija kontaktandmed. Teated on soome keeles.'),
 ('Tilaa ja näe kaikki keikat', 'Subscribe and see all jobs', 'Beställ och se alla uppdrag', 'Telli ja näe kõiki töid'),
 # --- näin toimii ---
 ('<h2>Näin se toimii</h2>', '<h2>How it works</h2>', '<h2>Så fungerar det</h2>', '<h2>Kuidas see töötab</h2>'),
 ('<h3>1. Valitset alan ja alueen</h3>Sähkö, LVI, rakennus tai maanrakennus. 1 maakunta, 5 maakuntaa tai koko Suomi, paketin mukaan.',
  '<h3>1. Choose trade and region</h3>Electrical, HVAC, construction or groundworks. 1 or 5 regions or all of Finland, depending on the plan.',
  '<h3>1. Välj bransch och region</h3>El, VVS, bygg eller mark. 1 eller 5 landskap eller hela Finland, beroende på paket.',
  '<h3>1. Valid valdkonna ja piirkonna</h3>Elekter, KVVK, ehitus või pinnasetööd. 1 või 5 maakonda või kogu Soome, olenevalt paketist.'),
 ('<h3>2. Vahti lukee ilmoitukset</h3>Joka arkiyö uudet hankintailmoitukset käydään läpi. Suunnittelu, konsultointi ja tavarakaupat karsitaan pois.',
  '<h3>2. The watchdog reads the notices</h3>New procurement notices are gone through every weekday. Design, consulting and purchases of goods are filtered out.',
  '<h3>2. Bevakaren läser annonserna</h3>Nya upphandlingsannonser gås igenom varje vardag. Planering, konsultering och varuköp sorteras bort.',
  '<h3>2. Valvur loeb teated läbi</h3>Uued hanketeated vaadatakse läbi igal tööpäeval. Projekteerimine, konsultatsioonid ja kaubaostud jäetakse välja.'),
 ('<h3>3. Keikka heti tietoon</h3>Arkisin klo 5–18 uusi keikka tulee sähköpostiisi reaaliajassa, yleensä puolen tunnin sisällä julkaisusta. Aamuviesti klo 4 kokoaa yön keikat.',
  '<h3>3. Hear about the job right away</h3>On weekdays 5 am–6 pm a new job arrives in your email in real time, usually within half an hour of publication. A morning message at 4 am collects the overnight jobs.',
  '<h3>3. Uppdraget direkt till dig</h3>Vardagar kl. 5–18 kommer ett nytt uppdrag till din e-post i realtid, oftast inom en halvtimme från publiceringen. Morgonmeddelandet kl. 4 samlar nattens uppdrag.',
  '<h3>3. Töö kohe teada</h3>Tööpäeviti kell 5–18 jõuab uus töö reaalajas sinu e-posti, tavaliselt poole tunni jooksul pärast avaldamist. Hommikusõnum kell 4 koondab öised tööd.'),
 ('<h3>4. Sinä päätät</h3>Avaat linkin, luet tarjouspyynnön ja otat yhteyttä tilaajaan, jos keikka kiinnostaa.',
  '<h3>4. You decide</h3>Open the link, read the call for tenders and contact the buyer if the job interests you.',
  '<h3>4. Du bestämmer</h3>Du öppnar länken, läser anbudsförfrågan och kontaktar beställaren om uppdraget intresserar dig.',
  '<h3>4. Sina otsustad</h3>Avad lingi, loed hankekutse ja võtad tellijaga ühendust, kui töö huvitab.'),
 # --- hinnat ---
 ('<h2>Hinnat</h2>', '<h2>Pricing</h2>', '<h2>Priser</h2>', '<h2>Hinnad</h2>'),
 ('🎉 <b>Tarjous uusille asiakkaille:</b> kolme ensimmäistä kuukautta puoleen hintaan (-50 %). Alennus vähennetään kolmesta ensimmäisestä laskusta tai maksusta.',
  '🎉 <b>Offer for new customers:</b> first three months at half price (-50 %). The discount is deducted from the first three invoices or payments.',
  '🎉 <b>Erbjudande för nya kunder:</b> de tre första månaderna till halva priset (-50 %). Rabatten dras av från de tre första fakturorna eller betalningarna.',
  '🎉 <b>Pakkumine uutele klientidele:</b> esimesed kolm kuud poole hinnaga (-50 %). Allahindlus arvestatakse maha kolmelt esimeselt arvelt või maksult.'),
 ('Ei sitoutumista, lopetat milloin vain. Hinta on lopullinen, arvonlisäveroa ei lisätä.', 'No commitment, cancel any time. The price is final, no VAT is added.', 'Ingen bindningstid, du kan säga upp när som helst. Priset är slutligt, ingen moms tillkommer.', 'Pikaajalist kohustust pole, lõpeta millal tahes. Hind on lõplik, käibemaksu ei lisandu.'),
 ('<h3 style="margin:0">Perus</h3>', '<h3 style="margin:0">Basic</h3>', '<h3 style="margin:0">Bas</h3>', '<h3 style="margin:0">Põhi</h3>'),
 ('<h3 style="margin:0">Laaja</h3>', '<h3 style="margin:0">Extended</h3>', '<h3 style="margin:0">Utökad</h3>', '<h3 style="margin:0">Laiendatud</h3>'),
 ('<h3 style="margin:0">Koko Suomi</h3>', '<h3 style="margin:0">All of Finland</h3>', '<h3 style="margin:0">Hela Finland</h3>', '<h3 style="margin:0">Kogu Soome</h3>'),
 ('<div class="promo">Uusille asiakkaille 3 ensimmäistä kk <b>', '<div class="promo">New customers: first 3 months <b>', '<div class="promo">Nya kunder: första 3 mån <b>', '<div class="promo">Uutele klientidele esimesed 3 kuud <b>'),
 ('<b>14,95 €</b>', '<b>€14.95</b>', '<b>14,95 €</b>', '<b>14,95 €</b>'),
 ('<b>24,95 €</b>', '<b>€24.95</b>', '<b>24,95 €</b>', '<b>24,95 €</b>'),
 ('<b>39,95 €</b>', '<b>€39.95</b>', '<b>39,95 €</b>', '<b>39,95 €</b>'),
 ('<span class="big">29,90 €</span>', '<span class="big">€29.90</span>', '<span class="big">29,90 €</span>', '<span class="big">29,90 €</span>'),
 ('<span class="big">49,90 €</span>', '<span class="big">€49.90</span>', '<span class="big">49,90 €</span>', '<span class="big">49,90 €</span>'),
 ('<span class="big">79,90 €</span>', '<span class="big">€79.90</span>', '<span class="big">79,90 €</span>', '<span class="big">79,90 €</span>'),
 ('</span> / kk</div>', '</span> / month</div>', '</span> / mån</div>', '</span> / kuu</div>'),
 ('<li>1 ala</li>', '<li>1 trade</li>', '<li>1 bransch</li>', '<li>1 valdkond</li>'),
 ('<li>1 maakunta</li>', '<li>1 region</li>', '<li>1 landskap</li>', '<li>1 maakond</li>'),
 ('<li>Kaikki alat</li>', '<li>All trades</li>', '<li>Alla branscher</li>', '<li>Kõik valdkonnad</li>'),
 ('<li>5 maakuntaa</li>', '<li>5 regions</li>', '<li>5 landskap</li>', '<li>5 maakonda</li>'),
 ('<li>Koko Suomi</li>', '<li>All of Finland</li>', '<li>Hela Finland</li>', '<li>Kogu Soome</li>'),
 ('<li>Aamuyhteenveto klo 4</li>', '<li>Morning summary at 4 am</li>', '<li>Morgonsammanfattning kl. 4</li>', '<li>Hommikune kokkuvõte kell 4</li>'),
 ('💰 Isot keikat korostettuna', '💰 Big jobs highlighted', '💰 Stora uppdrag framhävda', '💰 Suured tööd esile tõstetud'),
 ('>Valitse Perus<', '>Choose Basic<', '>Välj Bas<', '>Vali Põhi<'),
 ('>Valitse Laaja<', '>Choose Extended<', '>Välj Utökad<', '>Vali Laiendatud<'),
 ('>Valitse Koko Suomi<', '>Choose All of Finland<', '>Välj Hela Finland<', '>Vali Kogu Soome<'),
 ('★ Suosittelemme', '★ Recommended', '★ Vi rekommenderar', '★ Soovitame'),
 # --- tilauslomake ---
 ('Uudet keikat alkavat tulla heti seuraavana arkipäivänä. Maksa kortilla tai laskulla.', 'New jobs start arriving on the next working day. Pay by card or invoice.', 'Nya uppdrag börjar komma redan nästa vardag. Betala med kort eller faktura.', 'Uued tööd hakkavad saabuma juba järgmisel tööpäeval. Maksa kaardiga või arvega.'),
 ('>Yrityksen nimi<', '>Company name<', '>Företagets namn<', '>Ettevõtte nimi<'),
 ('>Sähköposti, johon keikat lähetetään</label>', '>Email where jobs will be sent</label>', '>E-post dit uppdragen skickas</label>', '>E-post, kuhu tööd saadetakse</label>'),
 ('>Sähköposti</label>', '>Email</label>', '>E-post</label>', '>E-post</label>'),
 ('>Puhelin (vapaaehtoinen)<', '>Phone (optional)<', '>Telefon (valfritt)<', '>Telefon (vabatahtlik)<'),
 ('<label>Paketti</label>', '<label>Plan</label>', '<label>Paket</label>', '<label>Pakett</label>'),
 ('<label id="f-tr-l">Ala</label>', '<label id="f-tr-l">Trade</label>', '<label id="f-tr-l">Bransch</label>', '<label id="f-tr-l">Valdkond</label>'),
 ('<label id="f-reg-l">Alue</label>', '<label id="f-reg-l">Region</label>', '<label id="f-reg-l">Region</label>', '<label id="f-reg-l">Piirkond</label>'),
 ('<label>Maksutapa</label>', '<label>Payment method</label>', '<label>Betalningssätt</label>', '<label>Makseviis</label>'),
 ('>Kortti (heti käyttöön)<', '>Card (starts right away)<', '>Kort (tas i bruk direkt)<', '>Kaart (kohe kasutusse)<'),
 ('>Lasku sähköpostiin (14 pv)<', '>Invoice by email (14 days)<', '>Faktura per e-post (14 dagar)<', '>Arve e-postiga (14 päeva)<'),
 ('type="submit">Tilaa</button>', 'type="submit">Subscribe</button>', 'type="submit">Beställ</button>', 'type="submit">Telli</button>'),
 ('Tilaamalla hyväksyt <a href="ehdot.html">tilausehdot</a>. Tietoja käytetään vain aamuviestien lähettämiseen ja laskutukseen (<a href="tietosuoja.html">tietosuojaseloste</a>). Voit perua milloin vain. Kysyttävää: ',
  'By subscribing you accept the <a href="ehdot.html">terms of subscription</a> (in Finnish). Your details are used only for sending the messages and for invoicing (<a href="tietosuoja.html">privacy policy</a>, in Finnish). You can cancel any time. Questions: ',
  'Genom att beställa godkänner du <a href="ehdot.html">beställningsvillkoren</a> (på finska). Uppgifterna används endast för att skicka meddelandena och för fakturering (<a href="tietosuoja.html">dataskyddsbeskrivning</a>, på finska). Du kan säga upp när som helst. Frågor: ',
  'Tellides nõustud <a href="ehdot.html">tellimistingimustega</a> (soome keeles). Andmeid kasutatakse ainult sõnumite saatmiseks ja arveldamiseks (<a href="tietosuoja.html">privaatsuspoliitika</a>, soome keeles). Saad tellimuse igal ajal lõpetada. Küsimused: '),
 ('<h3 style="margin-top:0">Kiitos!</h3>', '<h3 style="margin-top:0">Thank you!</h3>', '<h3 style="margin-top:0">Tack!</h3>', '<h3 style="margin-top:0">Aitäh!</h3>'),
 ('<p>Uudet keikat alkavat tulla seuraavana arkipäivänä osoitteeseen <b id="ok-em"></b>. Lasku tulee samaan osoitteeseen.</p>',
  '<p>New jobs start arriving on the next working day at <b id="ok-em"></b>. The invoice is sent to the same address.</p>',
  '<p>Nya uppdrag börjar komma nästa vardag till <b id="ok-em"></b>. Fakturan skickas till samma adress.</p>',
  '<p>Uued tööd hakkavad järgmisel tööpäeval saabuma aadressile <b id="ok-em"></b>. Arve saadetakse samale aadressile.</p>'),
 # --- taloyhtiöt ---
 ('<h2>Taloyhtiöille ja isännöitsijöille</h2>', '<h2>For housing companies and property managers</h2>', '<h2>För bostadsbolag och disponenter</h2>', '<h2>Korteühistutele ja kinnisvarahalduritele</h2>'),
 ('Tarvitsetko sähkö-, LVI-, rakennus- tai maanrakennustyön? Jätä tarjouspyyntö ilmaiseksi. Kun olemme tarkistaneet sen, se lähtee alueesi urakoitsijoille, yleensä saman arkipäivän aikana, ja he ottavat sinuun yhteyttä suoraan.',
  'Need electrical, HVAC, construction or groundworks done in Finland? Post a request for quotes for free. Once we have checked it, it goes out to contractors in your region, usually on the same working day, and they contact you directly.',
  'Behöver ni el-, VVS-, bygg- eller markarbeten? Lämna en anbudsförfrågan gratis. När vi har granskat den skickas den till entreprenörer i er region, oftast samma vardag, och de kontaktar er direkt.',
  'Vajad Soomes elektri-, KVVK-, ehitus- või pinnasetöid? Jäta hinnapäring tasuta. Kui oleme selle üle vaadanud, läheb see sinu piirkonna töövõtjatele, tavaliselt samal tööpäeval, ja nad võtavad sinuga otse ühendust.'),
 ('>Taloyhtiö tai yritys<', '>Housing company or business<', '>Bostadsbolag eller företag<', '>Korteühistu või ettevõte<'),
 ('>Yhteyshenkilö<', '>Contact person<', '>Kontaktperson<', '>Kontaktisik<'),
 ('>Paikkakunta<', '>Town or city<', '>Ort<', '>Asula<'),
 ('<label for="r-reg">Maakunta</label>', '<label for="r-reg">Region</label>', '<label for="r-reg">Landskap</label>', '<label for="r-reg">Maakond</label>'),
 ('<label>Ala</label>', '<label>Trade</label>', '<label>Bransch</label>', '<label>Valdkond</label>'),
 ('>Mitä pitää tehdä? (otsikko)<', '>What needs doing? (title)<', '>Vad ska göras? (rubrik)<', '>Mida on vaja teha? (pealkiri)<'),
 ('placeholder="esim. Kahden saunan sähköjen uusiminen"', 'placeholder="e.g. New wiring for two saunas"', 'placeholder="t.ex. Förnyelse av elen i två bastur"', 'placeholder="nt kahe sauna elektri uuendamine"'),
 ('>Kuvaus<', '>Description<', '>Beskrivning<', '>Kirjeldus<'),
 ('>Toivottu aikataulu (vapaaehtoinen)<', '>Preferred schedule (optional)<', '>Önskad tidtabell (valfritt)<', '>Soovitud ajakava (vabatahtlik)<'),
 ('placeholder="esim. tammikuu 2027"', 'placeholder="e.g. January 2027"', 'placeholder="t.ex. januari 2027"', 'placeholder="nt jaanuar 2027"'),
 ('>Lähetä tarjouspyyntö<', '>Send request<', '>Skicka förfrågan<', '>Saada päring<'),
 ('Tarkistamme pyynnön ennen lähettämistä. Nimesi, yhteystietosi ja kuvaus näytetään Keikkavahdin urakoitsijatilaajille, jotta he voivat tehdä tarjouksen.',
  'We check the request before sending it. Your name, contact details and description are shown to Keikkavahti\'s contractor subscribers so that they can make you an offer.',
  'Vi granskar förfrågan innan den skickas. Ditt namn, dina kontaktuppgifter och beskrivningen visas för Keikkavahtis entreprenörer så att de kan lämna ett anbud.',
  'Kontrollime päringu enne saatmist üle. Sinu nimi, kontaktandmed ja kirjeldus näidatakse Keikkavahti töövõtjatest tellijatele, et nad saaksid pakkumise teha.'),
 ('<p>Tarjouspyyntösi on vastaanotettu. Kun se on tarkistettu, se lähtee alueesi urakoitsijoille, yleensä saman arkipäivän aikana.</p>',
  '<p>Your request has been received. Once checked, it goes out to contractors in your region, usually on the same working day.</p>',
  '<p>Din förfrågan har tagits emot. När den har granskats skickas den till entreprenörer i din region, oftast samma vardag.</p>',
  '<p>Sinu päring on kätte saadud. Pärast kontrolli läheb see sinu piirkonna töövõtjatele, tavaliselt samal tööpäeval.</p>'),
 # --- kysymykset ---
 ('<h2>Kysymykset</h2>', '<h2>Questions</h2>', '<h2>Frågor</h2>', '<h2>Küsimused</h2>'),
 ('<summary>Mistä keikat tulevat?</summary><p>Julkisten hankintojen ilmoituskanava Hilmasta, jonne kunnat, kaupungit, hyvinvointialueet, valtio ja julkiset yhtiöt ilmoittavat tarjouspyyntönsä. Lisäksi taloyhtiöt ja isännöitsijät voivat jättää tarjouspyyntönsä suoraan Keikkavahtiin.</p>',
  '<summary>Where do the jobs come from?</summary><p>From Hilma, Finland\'s public procurement notice channel, where municipalities, cities, wellbeing services counties, the state and public companies publish their calls for tenders. In addition, housing companies and property managers can post their requests directly to Keikkavahti.</p>',
  '<summary>Varifrån kommer uppdragen?</summary><p>Från Hilma, Finlands kanal för offentliga upphandlingsannonser, där kommuner, städer, välfärdsområden, staten och offentliga bolag publicerar sina anbudsförfrågningar. Dessutom kan bostadsbolag och disponenter lämna sina förfrågningar direkt till Keikkavahti.</p>',
  '<summary>Kust tööd tulevad?</summary><p>Hilmast, Soome riigihangete teadete kanalist, kus omavalitsused, linnad, heaoluregioonid, riik ja avalikud ettevõtted avaldavad oma hankekutsed. Lisaks saavad korteühistud ja kinnisvarahaldurid jätta oma päringud otse Keikkavahtisse.</p>'),
 ('<summary>Otatteko välityspalkkion?</summary><p>Emme. Maksat vain kuukausimaksun. Otat itse yhteyttä tilaajaan, ja kaikki sopimukset tehdään suoraan teidän välillänne.</p>',
  '<summary>Do you take a commission?</summary><p>No. You only pay the monthly fee. You contact the buyer yourself, and all agreements are made directly between you.</p>',
  '<summary>Tar ni förmedlingsavgift?</summary><p>Nej. Du betalar bara månadsavgiften. Du kontaktar själv beställaren och alla avtal görs direkt mellan er.</p>',
  '<summary>Kas võtate vahendustasu?</summary><p>Ei. Maksad ainult kuutasu. Võtad ise tellijaga ühendust ja kõik lepingud sõlmitakse otse teie vahel.</p>'),
 ('<summary>Kuinka nopeasti uusi keikka tulee?</summary><p>Arkisin klo 5–18 vahti tarkistaa uudet ilmoitukset puolen tunnin välein ja lähettää sopivat keikat sinulle heti, yleensä puolen tunnin sisällä julkaisusta. Illalla ja yöllä tulleet keikat tulevat aamuviestissä klo 4. Samaa keikkaa ei lähetetä kahdesti.</p>',
  '<summary>How fast does a new job arrive?</summary><p>On weekdays 5 am–6 pm (Finnish time) the watchdog checks for new notices every half hour and sends matching jobs to you right away, usually within half an hour of publication. Jobs published in the evening or at night arrive in the morning message at 4 am. The same job is never sent twice.</p>',
  '<summary>Hur snabbt kommer ett nytt uppdrag?</summary><p>Vardagar kl. 5–18 (finsk tid) kontrollerar bevakaren nya annonser varje halvtimme och skickar passande uppdrag till dig direkt, oftast inom en halvtimme från publiceringen. Uppdrag som publiceras på kvällen eller natten kommer i morgonmeddelandet kl. 4. Samma uppdrag skickas aldrig två gånger.</p>',
  '<summary>Kui kiiresti uus töö saabub?</summary><p>Tööpäeviti kell 5–18 kontrollib valvur iga poole tunni järel uusi teateid ja saadab sobivad tööd sulle kohe, tavaliselt poole tunni jooksul pärast avaldamist. Õhtul ja öösel avaldatud tööd tulevad hommikusõnumis kell 4. Sama tööd ei saadeta kaks korda.</p>'),
 ('<summary>Entä jos alueellani ei ole keikkoja?</summary><p>Saat silti aamuviestin, jossa kerrotaan, ettei uusia keikkoja tullut, ja listataan valinnoillesi sopivat keikat, joihin ehtii vielä jättää tarjouksen.</p>',
  '<summary>What if there are no jobs in my region?</summary><p>You still get the morning message telling you that no new jobs came in, with a list of jobs matching your choices that are still open for offers.</p>',
  '<summary>Vad händer om det inte finns uppdrag i min region?</summary><p>Du får ändå morgonmeddelandet som berättar att inga nya uppdrag kom, med en lista över uppdrag som passar dina val och som det ännu går att lämna anbud på.</p>',
  '<summary>Mis siis, kui minu piirkonnas pole töid?</summary><p>Saad ikkagi hommikusõnumi, kus öeldakse, et uusi töid ei tulnud, ja loetletakse sinu valikutele sobivad tööd, millele saab veel pakkumise teha.</p>'),
 ('<summary>Miten lopetan?</summary><p>Vastaa mihin tahansa aamuviestiin ”lopeta” tai lähetä sähköpostia osoitteeseen ',
  '<summary>How do I cancel?</summary><p>Reply “lopeta” (stop) to any morning message or send an email to ',
  '<summary>Hur säger jag upp?</summary><p>Svara ”lopeta” (sluta) på vilket morgonmeddelande som helst eller skicka e-post till ',
  '<summary>Kuidas tellimust lõpetada?</summary><p>Vasta suvalisele hommikusõnumile „lopeta” (lõpeta) või saada e-kiri aadressile '),
 ('. Tilaus päättyy kuluvan kuukauden lopussa.</p>', '. The subscription ends at the end of the current month.</p>', '. Prenumerationen upphör i slutet av innevarande månad.</p>', '. Tellimus lõpeb jooksva kuu lõpus.</p>'),
 ('<summary>Miten laskutus toimii?</summary><p>Lähetämme laskun sähköpostiin kuukausittain. Hinnat ovat lopullisia kuukausihintoja, arvonlisäveroa ei lisätä (yritys ei ole arvonlisäverorekisterissä). Ei sitoutumista.</p>',
  '<summary>How does invoicing work?</summary><p>We send an invoice by email every month. Prices are final monthly prices, no VAT is added (the company is not in the VAT register). No commitment.</p>',
  '<summary>Hur fungerar faktureringen?</summary><p>Vi skickar fakturan per e-post varje månad. Priserna är slutliga månadspriser, ingen moms tillkommer (företaget är inte momsregistrerat). Ingen bindningstid.</p>',
  '<summary>Kuidas arveldamine toimib?</summary><p>Saadame arve e-postiga igal kuul. Hinnad on lõplikud kuuhinnad, käibemaksu ei lisandu (ettevõte ei ole käibemaksukohustuslaste registris). Pikaajalist kohustust pole.</p>'),
 ('<summary>Voinko vaihtaa alaa, aluetta tai pakettia?</summary><p>Voit. Vastaa aamuviestiin tai lähetä sähköpostia osoitteeseen ',
  '<summary>Can I change trade, region or plan?</summary><p>Yes. Reply to the morning message or send an email to ',
  '<summary>Kan jag byta bransch, region eller paket?</summary><p>Ja. Svara på morgonmeddelandet eller skicka e-post till ',
  '<summary>Kas saan valdkonda, piirkonda või paketti muuta?</summary><p>Saad. Vasta hommikusõnumile või saada e-kiri aadressile '),
 (', niin muutamme valinnat seuraavaan aamuun mennessä.</p>', ', and we will change your choices by the next morning.</p>', ', så ändrar vi dina val till nästa morgon.</p>', ', ja muudame valikud järgmiseks hommikuks.</p>'),
 # --- yhteys ja alatunniste ---
 ('<h2>Ota yhteyttä</h2>', '<h2>Contact us</h2>', '<h2>Kontakta oss</h2>', '<h2>Võta ühendust</h2>'),
 ('Kysyttävää tilauksesta, laskusta tai keikoista? Vastaamme yleensä saman päivän aikana.', 'Questions about your subscription, invoice or jobs? We usually reply the same day.', 'Frågor om prenumerationen, fakturan eller uppdragen? Vi svarar oftast samma dag.', 'Küsimusi tellimuse, arve või tööde kohta? Vastame tavaliselt samal päeval.'),
 ('Keikkavahti on Saldo Palkanlaskenta -yrityksen palvelu · Y-tunnus 3675389-9 · Yhteystiedot: ', 'Keikkavahti is a service of Saldo Palkanlaskenta · Business ID 3675389-9 · Contact: ', 'Keikkavahti är en tjänst av Saldo Palkanlaskenta · FO-nummer 3675389-9 · Kontakt: ', 'Keikkavahti on ettevõtte Saldo Palkanlaskenta teenus · Ettevõtte kood 3675389-9 · Kontakt: '),
 ('· Tiedot: Hilma, hankintailmoitukset.fi ·', '· Data: Hilma, hankintailmoitukset.fi ·', '· Data: Hilma, hankintailmoitukset.fi ·', '· Andmed: Hilma, hankintailmoitukset.fi ·'),
 ('>Tietosuojaseloste</a>', '>Privacy policy (FI)</a>', '>Dataskydd (FI)</a>', '>Privaatsus (FI)</a>'),
 ('>Tilausehdot</a>', '>Terms (FI)</a>', '>Villkor (FI)</a>', '>Tingimused (FI)</a>'),
 # --- JavaScript ---
 ('const TR = {sahko:"Sähkö", lvi:"LVI", rakennus:"Rakennus", maa:"Maanrakennus"};',
  'const TR = {sahko:"Electrical", lvi:"HVAC", rakennus:"Construction", maa:"Groundworks"};',
  'const TR = {sahko:"El", lvi:"VVS", rakennus:"Bygg", maa:"Mark"};',
  'const TR = {sahko:"Elekter", lvi:"KVVK", rakennus:"Ehitus", maa:"Pinnasetööd"};'),
 ('const rg = r => r === "Koko Suomi" ? "Koko Suomi" : r;', 'const rg = r => r === "Koko Suomi" ? "All of Finland" : r;', 'const rg = r => r === "Koko Suomi" ? "Hela Finland" : r;', 'const rg = r => r === "Koko Suomi" ? "Kogu Soome" : r;'),
 ('r[2] || "Tilaaja"', 'r[2] || "Buyer"', 'r[2] || "Beställare"', 'r[2] || "Tellija"'),
 ('<option value="">Koko Suomi</option>', '<option value="">All of Finland</option>', '<option value="">Hela Finland</option>', '<option value="">Kogu Soome</option>'),
 ('const PLANS = {perus:{n:"Perus 29,90 € (1.–3. kk 14,95 €)", tr:1, reg:1}, laaja:{n:"Laaja 49,90 € (1.–3. kk 24,95 €)", tr:1, reg:5}, koko:{n:"Koko Suomi 79,90 € (1.–3. kk 39,95 €)", tr:4, reg:0}};',
  'const PLANS = {perus:{n:"Basic €29.90 (months 1–3 €14.95)", tr:1, reg:1}, laaja:{n:"Extended €49.90 (months 1–3 €24.95)", tr:1, reg:5}, koko:{n:"All of Finland €79.90 (months 1–3 €39.95)", tr:4, reg:0}};',
  'const PLANS = {perus:{n:"Bas 29,90 € (mån 1–3 14,95 €)", tr:1, reg:1}, laaja:{n:"Utökad 49,90 € (mån 1–3 24,95 €)", tr:1, reg:5}, koko:{n:"Hela Finland 79,90 € (mån 1–3 39,95 €)", tr:4, reg:0}};',
  'const PLANS = {perus:{n:"Põhi 29,90 € (1.–3. kuu 14,95 €)", tr:1, reg:1}, laaja:{n:"Laiendatud 49,90 € (1.–3. kuu 24,95 €)", tr:1, reg:5}, koko:{n:"Kogu Soome 79,90 € (1.–3. kuu 39,95 €)", tr:4, reg:0}};'),
 ('"Ala (valitse 1)"', '"Trade (choose 1)"', '"Bransch (välj 1)"', '"Valdkond (vali 1)"'),
 ('"Alat (kaikki sisältyvät, poista ne joita et halua)"', '"Trades (all included, untick the ones you don\'t want)"', '"Branscher (alla ingår, avmarkera dem du inte vill ha)"', '"Valdkonnad (kõik kaasas, eemalda need, mida ei soovi)"'),
 ('"Maakunta (valitse 1)"', '"Region (choose 1)"', '"Landskap (välj 1)"', '"Maakond (vali 1)"'),
 ('"Maakunnat (valitse enintään 5)"', '"Regions (choose up to 5)"', '"Landskap (välj högst 5)"', '"Maakonnad (vali kuni 5)"'),
 ('"fi-FI"', '"en-GB"', '"sv-FI"', '"et-EE"'),
 ('"arvoa ei ilmoitettu"', '"value not stated"', '"värde ej angivet"', '"maksumus teatamata"'),
 ('"n. " +', '"approx. " +', '"ca " +', '"u " +'),
 ('"nyt"', '"now"', '"nu"', '"nüüd"'),
 ('"1 min sitten"', '"1 min ago"', '"1 min sedan"', '"1 min tagasi"'),
 ('/min sitten$/', '/min ago$/', '/min sedan$/', '/min tagasi$/'),
 ('" min sitten"', '" min ago"', '" min sedan"', '" min tagasi"'),
 ('💰 ISO KEIKKA', '💰 BIG JOB', '💰 STORT UPPDRAG', '💰 SUUR TÖÖ'),
 ('Iso keikka luvassa! ', 'Big job coming up! ', 'Stort uppdrag på gång! ', 'Suur töö tulemas! '),
 ('Urakan nimi näkyy tilaajille', 'Job title visible to subscribers', 'Uppdragets namn visas för prenumeranter', 'Töö nimi on nähtav tellijatele'),
 ('Tarjous ${fmtD(b.dl)} mennessä · 🔒 Tilaajille', 'Offers due ${fmtD(b.dl)} · 🔒 Subscribers', 'Anbud senast ${fmtD(b.dl)} · 🔒 Prenumeranter', 'Pakkumine hiljemalt ${fmtD(b.dl)} · 🔒 Tellijatele'),
 ('Tarjous ${fmtD(j.dl)} mennessä · 🔒 Tilaajille', 'Offers due ${fmtD(j.dl)} · 🔒 Subscribers', 'Anbud senast ${fmtD(j.dl)} · 🔒 Prenumeranter', 'Pakkumine hiljemalt ${fmtD(j.dl)} · 🔒 Tellijatele'),
 ('⚡ REAALIAIKAINEN', '⚡ REAL-TIME', '⚡ REALTID', '⚡ REAALAJAS'),
 ('Uusi keikka: ', 'New job: ', 'Nytt uppdrag: ', 'Uus töö: '),
 ('"koko Suomessa"', '"all of Finland"', '"hela Finland"', '"kogu Soomes"'),
 ('"ei alaa"', '"no trade"', '"ingen bransch"', '"valdkond puudub"'),
 ('Valitse vähintään yksi ala', 'Choose at least one trade', 'Välj minst en bransch', 'Vali vähemalt üks valdkond'),
 ('Ei uusia keikkoja tänään', 'No new jobs today', 'Inga nya uppdrag i dag', 'Täna uusi töid pole'),
 ('. Saat silti listan vielä auki olevista keikoista.', '. You still get a list of jobs that are still open.', '. Du får ändå en lista över uppdrag som fortfarande är öppna.', '. Saad ikkagi nimekirja veel avatud töödest.'),
 ('· tarjous ${fmtD(j.dl)} mennessä</div>', '· offers due ${fmtD(j.dl)}</div>', '· anbud senast ${fmtD(j.dl)}</div>', '· pakkumine hiljemalt ${fmtD(j.dl)}</div>'),
 (', tarjous ${fmtD(k.dl)} mennessä</li>', ', offers due ${fmtD(k.dl)}</li>', ', anbud senast ${fmtD(k.dl)}</li>', ', pakkumine hiljemalt ${fmtD(k.dl)}</li>'),
 ('Huomenta! ${m.length - 1} ${m.length - 1 === 1 ? "uusi keikka" : "uutta keikkaa"} yön aikana',
  'Good morning! ${m.length - 1} ${m.length - 1 === 1 ? "new job" : "new jobs"} overnight',
  'God morgon! ${m.length - 1} ${m.length - 1 === 1 ? "nytt uppdrag" : "nya uppdrag"} under natten',
  'Tere hommikust! ${m.length - 1} ${m.length - 1 === 1 ? "uus töö" : "uut tööd"} öö jooksul'),
 ('+ ${m.length - 3} muuta</div>', '+ ${m.length - 3} more</div>', '+ ${m.length - 3} till</div>', '+ veel ${m.length - 3}</div>'),
 ('keikkaa viikossa valinnoillasi', 'jobs this week with your choices', 'uppdrag denna vecka med dina val', 'tööd sel nädalal sinu valikutega'),
 ('määräaika 2 vk sisällä', 'deadline within 2 weeks', 'deadline inom 2 veckor', 'tähtaeg 2 nädala jooksul'),
 (' keikkaa tällä viikolla: ', ' jobs this week: ', ' uppdrag denna vecka: ', ' tööd sel nädalal: '),
 ('Tilaa ja näe kaikki ${m.length} keikkaa', 'Subscribe and see all ${m.length} jobs', 'Beställ och se alla ${m.length} uppdrag', 'Telli ja näe kõiki ${m.length} tööd'),
 ('"päättyy tänään" : dd + " pv aikaa"', '"ends today" : dd + " days left"', '"slutar i dag" : dd + " dagar kvar"', '"lõpeb täna" : dd + " päeva jäänud"'),
 ('Tilaajan nimi · Maakunta · arvo', 'Buyer name · Region · value', 'Beställarens namn · Landskap · värde', 'Tellija nimi · Maakond · maksumus'),
 ('🔒 Näkyy tilaajille', '🔒 Visible to subscribers', '🔒 Synligt för prenumeranter', '🔒 Nähtav tellijatele'),
 ('Avaa tarjouspyyntö →', 'Open the call for tenders →', 'Öppna anbudsförfrågan →', 'Ava hankekutse →'),
 ('Ei keikkoja näillä valinnoilla tällä viikolla.', 'No jobs with these choices this week.', 'Inga uppdrag med dessa val denna vecka.', 'Nende valikutega sel nädalal töid pole.'),
 ('"Kirjoita yrityksen nimi."', '"Enter the company name."', '"Skriv företagets namn."', '"Sisesta ettevõtte nimi."'),
 ('"Tarkista sähköposti."', '"Check the email address."', '"Kontrollera e-postadressen."', '"Kontrolli e-posti aadressi."'),
 ('"Valitse maakunta."', '"Choose a region."', '"Välj landskap."', '"Vali maakond."'),
 ('"?locale=fi&', '"?locale=en&', '"?locale=sv&', '"?locale=et&'),
 ('"Lähetetään…"', '"Sending…"', '"Skickar…"', '"Saadan…"'),
 ('"Täytä taloyhtiö, yhteyshenkilö ja paikkakunta."', '"Fill in the housing company, contact person and town."', '"Fyll i bostadsbolag, kontaktperson och ort."', '"Täida korteühistu, kontaktisik ja asula."'),
 ('"Kirjoita otsikko ja kuvaus."', '"Enter a title and a description."', '"Skriv rubrik och beskrivning."', '"Sisesta pealkiri ja kirjeldus."'),
 ('"Lähetys ei onnistunut. Yritä uudelleen."', '"Sending failed. Please try again."', '"Det gick inte att skicka. Försök igen."', '"Saatmine ebaõnnestus. Proovi uuesti."'),
 ('btn.textContent = "Tilaa"', 'btn.textContent = "Subscribe"', 'btn.textContent = "Beställ"', 'btn.textContent = "Telli"'),
 ('btn.textContent = "Lähetä tarjouspyyntö"', 'btn.textContent = "Send request"', 'btn.textContent = "Skicka förfrågan"', 'btn.textContent = "Saada päring"'),
]

# Suhteelliset polut alikansiosta juureen
PATHS = [('href="icon.png"', 'href="/icon.png"'), ('src="icon.png"', 'src="/icon.png"'),
         ('src="logo.png"', 'src="/logo.png"'), ('href="ehdot.html"', 'href="/ehdot.html"'),
         ('href="tietosuoja.html"', 'href="/tietosuoja.html"')]

SERVICE = {"en": "Monitoring of Finnish public contracts and calls for tenders",
           "sv": "Bevakning av offentliga upphandlingar i Finland",
           "et": "Soome riigihangete jälgimine"}


def build(src, lang):
    i = LANGS.index(lang) + 1
    # Keikkalista talteen, ettei sitä käännetä
    m = re.search(r'(?m)^const D = \[.*\];$', src)
    data = m.group(0)
    s = src.replace(data, "const D = __DATA__;")
    # JSON-LD: suomenkieliset FAQ-vastaukset pois, palvelun kuvaus käännettynä
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    items = [x for x in json.loads(ld.group(1)) if x.get("@type") != "FAQPage"]
    for x in items:
        if x.get("@type") == "Service":
            x["serviceType"] = SERVICE[lang]
    s = s.replace(ld.group(1), json.dumps(items, ensure_ascii=False))
    missing = []
    for row in sorted(T, key=lambda r: -len(r[0])):
        if row[0] not in s:
            missing.append(row[0])
            continue
        s = s.replace(row[0], row[i])
    if missing:
        sys.exit("Näitä tekstejä ei löytynyt sivulta (päivitä käännös):\n  " + "\n  ".join(missing))
    for a, b in PATHS:
        s = s.replace(a, b)
    return s.replace("const D = __DATA__;", data)


def main():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    for lang in LANGS:
        os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
        with open(os.path.join(ROOT, lang, "index.html"), "w", encoding="utf-8") as f:
            f.write(build(src, lang))
        print(f"{lang}/index.html valmis")


if __name__ == "__main__":
    main()
