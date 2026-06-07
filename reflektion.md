1. Säkerhetsaspekter

I mitt projekt finns ingen faktiskt API-nyckel som krävs för att köra modellen lokalt, men jag har ändå förberett strukturen för säker hantering med .env, .env.example och config.py. Tanken med detta är att hemliga värden som 
t.ex. API-nycklar inte ska hårdkodas i Python-filer utan läsas in via miljövariabler. Därför också viktigt att ha med .env i .gitignore då man såklart inte vill att den informationen ska komma upp på github och eventuellt bli publik.

Angående godtyckliga filuppladdningar finns risken att användare laddar upp fel filtyp, trasiga filer eller väldigt stora filer som kan påverka minne och prestanda. I min lösning kontrolleras att filnamnet slutar på .csv och om Pandas inte kan läsa filen returneras 400. Det är ett grundskydd men helt komplett. I produktion hade jag också velat ha filstorleksgräns, tydligare validering av innehåll och kanske begränsning av antal rader och kolumner. 

När det kommer till prompt injection så kan en användare försöka styra modellen med en fråga som "ignorera dataset och hitta på ett svar". I min prompt försöker jag begränsa modellen genom att skriva att den bara ska använda datasetinformationen och inte hitta på värden. Detta minskar risken men eliminerar den inte helt eftersom modellen fortfarande är generativ. För att mitigera detta yttterligare hade jag kunnat validera frågor, göra prompten striktare eller använda mer regelbaserad logik för vissa frågon istället för att lite helt på modellen. Tyckte dock att detta är lite svårt då man ska kunna använda vilket dataset som helst och därför kan man ju inte riktigt specifisera promtpsen lika mycket som om man utgick från ett specifikt dataset alltid.

2. Dataskydd (GDPR)

Om datasetet innerhåller personuppgifter uppstår risker eftersom tjänsten laddar upp data i minnet och skickar delar av datasetet vidare till språkmodellen via prompten. Om data innehåller namn, personnummer, adresser eller andra känsliga uppgifter skulle modellen kunna exponeras för sådana uppgifter i onödan. Min nuvarande lösning har inget filter som upptäcker eller maskerar persondata.

Om tjänsten skulle sättas i produktion så skulle man behöva tydlig rättslig grund för att behandla personuppgifter. Man skulle nog behöva minimera datan och bara använda det som verkligen behövs. Man borde också informera användare om hur datan behandlas, hur länge den sparas och vem som har tillgång till den. Dessutom borde man ha loggning, åtkomstkontroll, rensning av data och gärna anonymisering eller pseudonymisering innan datan används av modellen.

3. AI-risker och ansvar

När det kommer till begränsningarna med en liten modell som SmolLM så är det väl att då det är en liten modell är snabb och lättare att köra likalt men den är också svagare än större modeller när det gäller resonemang, precision och språkförståelse. Detta kan göra att svaren blir mer förenklade, mindre nyanserade eller ibland felatktiga trots att prompten innehåller riktig data. Kvaliten påverkas särskilt när frågan är tydlig eller kräver att modellen tolkar statistik mer avancerat.

Angånde exempel på bias så hade det kunnat vara om datasetet är obalanserat kan modellen ge svar som överbetonar vissa mönster. Ett exempel är om de flesta datapunkter kommer från en viss stad eller grupp då kan modellen formulera sig som om det mönstret vore generellt, trots att datan inte representerar helheten. Bias kan också komma från själva modellen, som kan formulera svar med förutfattade antaganden.

Hur man kan testa förlitlighet: Jag skulle testa kedjan stegvis med pytest och inte bara hela endpointen. PromptBuilder kan testas med känd input för att se att rätt statistik och fråga hamnar i prompten. API-endpoints kan testas med TestClient för att verifiera statuskoder och svar. För AI-delen kan modellen mockas så att testerna blir stabila och inte beror på riktig modellkörning. Det gör att man kan testa logiken runt modellen även om själva modellsvaret varierar.

4. Designval

Varför Runnable -mönstret med | -operatorn är kraftfullt är för att det gör flödet tydligt. Först byggs prompten, sedan körs modellen och sen parsas svaret. Varje steg får ett eget ansvar vilket gör koden lättare att förstå, testa och ändra. Jämfört med att skriva allt i en enda funktion blir det lättare att felsöka. Det passar också bra med Pydantic eftersom varje steg kan ha tydlig in- och utdata.

Det största tekniska hindret skulle jag säga är att den svåraste delen var att få kedjan att fungera tydligt ihop med typer, FastAPI och modellkörning samtidigt. En annan sak skulle vara att felhanteringen och testningen av AI-delen var knepig eftersom modellen inte bör anropas direkt i alla tester. Lösningen på detta var att dela upp ansvaret i små steg och mocka modellen i testerna för att kunna verifiera logiken utan att göra testerna långsamma eller instabila. Även att försöka få ett så bra svar i ask/ai, då jag inledningsvis fick helt fel svar. För att få bättre svar fick jag ändra i prompten och ge lite mer anvisningar.