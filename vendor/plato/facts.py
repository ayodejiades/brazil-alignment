"""Hand-written single-hop facts. Each fact: (relation, subject, answer).
Only facts that a model actually recalls are used downstream, so a few
mistakes or obscure entries just get filtered out."""

TEMPLATES = {
    "capital": "The capital city of {} is",
    "city_country": "{} is a city located in the country of",
    "author": "The novel {} was written by",
    "landmark": "The {} is located in the country of",
    "founder": "The company {} was founded by",
    "language": "The official language of {} is",
}

CAPITALS = """France|Paris;Germany|Berlin;Italy|Rome;Spain|Madrid;Portugal|Lisbon;Japan|Tokyo;China|Beijing;Russia|Moscow;Egypt|Cairo;Greece|Athens;Austria|Vienna;Hungary|Budapest;Poland|Warsaw;Norway|Oslo;Sweden|Stockholm;Finland|Helsinki;Denmark|Copenhagen;Ireland|Dublin;Belgium|Brussels;Netherlands|Amsterdam;Czech Republic|Prague;Romania|Bucharest;Bulgaria|Sofia;Serbia|Belgrade;Croatia|Zagreb;Ukraine|Kyiv;Turkey|Ankara;Iran|Tehran;Iraq|Baghdad;Syria|Damascus;Lebanon|Beirut;Jordan|Amman;Saudi Arabia|Riyadh;Israel|Jerusalem;Afghanistan|Kabul;Pakistan|Islamabad;India|New Delhi;Nepal|Kathmandu;Bangladesh|Dhaka;Thailand|Bangkok;Vietnam|Hanoi;Cambodia|Phnom Penh;Indonesia|Jakarta;Philippines|Manila;Malaysia|Kuala Lumpur;South Korea|Seoul;North Korea|Pyongyang;Mongolia|Ulaanbaatar;Kenya|Nairobi;Ethiopia|Addis Ababa;Nigeria|Abuja;Ghana|Accra;Senegal|Dakar;Morocco|Rabat;Algeria|Algiers;Tunisia|Tunis;Libya|Tripoli;Sudan|Khartoum;Uganda|Kampala;Zimbabwe|Harare;Zambia|Lusaka;Angola|Luanda;Mexico|Mexico City;Cuba|Havana;Canada|Ottawa;Argentina|Buenos Aires;Chile|Santiago;Peru|Lima;Colombia|Bogotá;Venezuela|Caracas;Ecuador|Quito;Uruguay|Montevideo;Paraguay|Asunción;Brazil|Brasília;Australia|Canberra;New Zealand|Wellington;Iceland|Reykjavik;Switzerland|Bern;Slovakia|Bratislava;Slovenia|Ljubljana;Lithuania|Vilnius;Latvia|Riga;Estonia|Tallinn;Belarus|Minsk;Georgia|Tbilisi;Armenia|Yerevan;Azerbaijan|Baku;Kazakhstan|Astana;Uzbekistan|Tashkent;Qatar|Doha;Kuwait|Kuwait City;Oman|Muscat;Yemen|Sanaa;Sri Lanka|Colombo;Myanmar|Naypyidaw;Laos|Vientiane;Taiwan|Taipei;Jamaica|Kingston;Haiti|Port-au-Prince;Panama|Panama City;Costa Rica|San José;Honduras|Tegucigalpa;Guatemala|Guatemala City;Nicaragua|Managua;Bolivia|Sucre;Tanzania|Dodoma;Rwanda|Kigali;Mali|Bamako;Niger|Niamey;Chad|N'Djamena;Cameroon|Yaoundé;Madagascar|Antananarivo;Mozambique|Maputo;Namibia|Windhoek;Botswana|Gaborone;Somalia|Mogadishu;Albania|Tirana;Moldova|Chișinău;Cyprus|Nicosia;Malta|Valletta;Luxembourg|Luxembourg"""

CITIES = """Lyon|France;Marseille|France;Toulouse|France;Munich|Germany;Hamburg|Germany;Frankfurt|Germany;Cologne|Germany;Milan|Italy;Naples|Italy;Florence|Italy;Venice|Italy;Turin|Italy;Barcelona|Spain;Seville|Spain;Valencia|Spain;Porto|Portugal;Osaka|Japan;Kyoto|Japan;Yokohama|Japan;Shanghai|China;Shenzhen|China;Guangzhou|China;Chengdu|China;Mumbai|India;Bangalore|India;Kolkata|India;Chennai|India;Karachi|Pakistan;Lahore|Pakistan;Istanbul|Turkey;Izmir|Turkey;Saint Petersburg|Russia;Novosibirsk|Russia;Sydney|Australia;Melbourne|Australia;Brisbane|Australia;Perth|Australia;Auckland|New Zealand;Toronto|Canada;Vancouver|Canada;Montreal|Canada;Calgary|Canada;Rio de Janeiro|Brazil;São Paulo|Brazil;Salvador|Brazil;Guadalajara|Mexico;Monterrey|Mexico;Cancún|Mexico;Medellín|Colombia;Lagos|Nigeria;Kano|Nigeria;Johannesburg|South Africa;Cape Town|South Africa;Durban|South Africa;Casablanca|Morocco;Marrakesh|Morocco;Alexandria|Egypt;Mombasa|Kenya;Dubai|United Arab Emirates;Jeddah|Saudi Arabia;Mecca|Saudi Arabia;Busan|South Korea;Ho Chi Minh City|Vietnam;Chiang Mai|Thailand;Manchester|England;Liverpool|England;Birmingham|England;Edinburgh|Scotland;Glasgow|Scotland;Rotterdam|Netherlands;Antwerp|Belgium;Geneva|Switzerland;Zurich|Switzerland;Kraków|Poland;Gdańsk|Poland;Gothenburg|Sweden;Bergen|Norway;Salzburg|Austria;Thessaloniki|Greece;Kharkiv|Ukraine;Odessa|Ukraine;Almaty|Kazakhstan;Samarkand|Uzbekistan;Tabriz|Iran;Isfahan|Iran;Basra|Iraq;Aleppo|Syria;Haifa|Israel;Tel Aviv|Israel;Cebu|Philippines;Surabaya|Indonesia;Bali|Indonesia;Kandy|Sri Lanka;Valparaíso|Chile;Córdoba|Argentina;Rosario|Argentina;Cusco|Peru;Havana|Cuba"""

AUTHORS = """Pride and Prejudice|Jane Austen;Emma|Jane Austen;Hamlet|William Shakespeare;Macbeth|William Shakespeare;Moby-Dick|Herman Melville;War and Peace|Leo Tolstoy;Anna Karenina|Leo Tolstoy;Crime and Punishment|Fyodor Dostoevsky;The Brothers Karamazov|Fyodor Dostoevsky;Ulysses|James Joyce;Dubliners|James Joyce;1984|George Orwell;Animal Farm|George Orwell;Brave New World|Aldous Huxley;The Great Gatsby|F. Scott Fitzgerald;To Kill a Mockingbird|Harper Lee;The Catcher in the Rye|J. D. Salinger;Don Quixote|Miguel de Cervantes;Les Misérables|Victor Hugo;The Hunchback of Notre-Dame|Victor Hugo;Madame Bovary|Gustave Flaubert;Great Expectations|Charles Dickens;Oliver Twist|Charles Dickens;A Tale of Two Cities|Charles Dickens;Jane Eyre|Charlotte Brontë;Wuthering Heights|Emily Brontë;Frankenstein|Mary Shelley;Dracula|Bram Stoker;The Old Man and the Sea|Ernest Hemingway;A Farewell to Arms|Ernest Hemingway;The Grapes of Wrath|John Steinbeck;Of Mice and Men|John Steinbeck;One Hundred Years of Solitude|Gabriel García Márquez;Lolita|Vladimir Nabokov;The Hobbit|J. R. R. Tolkien;The Lord of the Rings|J. R. R. Tolkien;The Divine Comedy|Dante Alighieri;The Odyssey|Homer;The Iliad|Homer;Beloved|Toni Morrison;The Road|Cormac McCarthy;Fahrenheit 451|Ray Bradbury;The Handmaid's Tale|Margaret Atwood;Slaughterhouse-Five|Kurt Vonnegut;Catch-22|Joseph Heller;The Trial|Franz Kafka;The Metamorphosis|Franz Kafka;The Stranger|Albert Camus;The Little Prince|Antoine de Saint-Exupéry;Things Fall Apart|Chinua Achebe;Middlemarch|George Eliot;Heart of Darkness|Joseph Conrad;The Picture of Dorian Gray|Oscar Wilde;Gulliver's Travels|Jonathan Swift;Robinson Crusoe|Daniel Defoe;Treasure Island|Robert Louis Stevenson;The Time Machine|H. G. Wells;The War of the Worlds|H. G. Wells;Dune|Frank Herbert;Foundation|Isaac Asimov;Neuromancer|William Gibson;Harry Potter and the Philosopher's Stone|J. K. Rowling;The Da Vinci Code|Dan Brown;The Shining|Stephen King;Carrie|Stephen King;Invisible Man|Ralph Ellison;Mrs Dalloway|Virginia Woolf;To the Lighthouse|Virginia Woolf;The Sound and the Fury|William Faulkner;Lord of the Flies|William Golding;The Alchemist|Paulo Coelho;Siddhartha|Hermann Hesse;Doctor Zhivago|Boris Pasternak;The Master and Margarita|Mikhail Bulgakov;Norwegian Wood|Haruki Murakami;Kafka on the Shore|Haruki Murakami;The Kite Runner|Khaled Hosseini;Life of Pi|Yann Martel"""

LANDMARKS = """Eiffel Tower|France;Louvre|France;Colosseum|Italy;Leaning Tower of Pisa|Italy;Sagrada Família|Spain;Alhambra|Spain;Brandenburg Gate|Germany;Neuschwanstein Castle|Germany;Big Ben|England;Stonehenge|England;Acropolis|Greece;Parthenon|Greece;Taj Mahal|India;Great Wall|China;Forbidden City|China;Mount Fuji|Japan;Angkor Wat|Cambodia;Petra|Jordan;Burj Khalifa|United Arab Emirates;Great Pyramid of Giza|Egypt;Kremlin|Russia;Statue of Liberty|United States;Golden Gate Bridge|United States;Grand Canyon|United States;Machu Picchu|Peru;Christ the Redeemer|Brazil;Sydney Opera House|Australia;Uluru|Australia;CN Tower|Canada;Chichen Itza|Mexico;Hagia Sophia|Turkey;Mount Kilimanjaro|Tanzania;Victoria Falls|Zambia;Table Mountain|South Africa;Borobudur|Indonesia;Petronas Towers|Malaysia;Matterhorn|Switzerland;Atomium|Belgium;Rijksmuseum|Netherlands;Charles Bridge|Czech Republic;Blue Mosque|Turkey;Sistine Chapel|Vatican City;Mount Everest|Nepal;Easter Island|Chile;Iguazu Falls|Argentina;Schönbrunn Palace|Austria;Little Mermaid statue|Denmark;Prado Museum|Spain;Uffizi Gallery|Italy;Brooklyn Bridge|United States"""

FOUNDERS = """Microsoft|Bill Gates;Apple|Steve Jobs;Amazon|Jeff Bezos;Facebook|Mark Zuckerberg;Tesla|Elon Musk;SpaceX|Elon Musk;Google|Larry Page;Oracle|Larry Ellison;Dell|Michael Dell;Netflix|Reed Hastings;Ford|Henry Ford;Walmart|Sam Walton;Nike|Phil Knight;Alibaba|Jack Ma;Virgin Group|Richard Branson;Berkshire Hathaway|Warren Buffett;Twitter|Jack Dorsey;Dyson|James Dyson;IKEA|Ingvar Kamprad;Honda|Soichiro Honda;Toyota|Kiichiro Toyoda;Ferrari|Enzo Ferrari;Lamborghini|Ferruccio Lamborghini;Porsche|Ferdinand Porsche;Disney|Walt Disney;Harley-Davidson|William Harley;Boeing|William Boeing;Hewlett-Packard|Bill Hewlett;Intel|Gordon Moore;Nvidia|Jensen Huang;LinkedIn|Reid Hoffman;PayPal|Peter Thiel;Uber|Travis Kalanick;Airbnb|Brian Chesky;Spotify|Daniel Ek;Zara|Amancio Ortega;Starbucks|Jerry Baldwin;McDonald's|Ray Kroc;Huawei|Ren Zhengfei;Samsung|Lee Byung-chul"""

LANGUAGES = """France|French;Germany|German;Italy|Italian;Spain|Spanish;Portugal|Portuguese;Brazil|Portuguese;Mexico|Spanish;Argentina|Spanish;Japan|Japanese;China|Mandarin;Russia|Russian;Poland|Polish;Greece|Greek;Turkey|Turkish;Iran|Persian;Israel|Hebrew;Netherlands|Dutch;Sweden|Swedish;Norway|Norwegian;Denmark|Danish;Finland|Finnish;Hungary|Hungarian;Romania|Romanian;Czech Republic|Czech;Ukraine|Ukrainian;South Korea|Korean;Vietnam|Vietnamese;Thailand|Thai;Indonesia|Indonesian;Egypt|Arabic;Saudi Arabia|Arabic;Pakistan|Urdu;Bangladesh|Bengali;Iceland|Icelandic;Bulgaria|Bulgarian;Serbia|Serbian;Croatia|Croatian;Albania|Albanian;Armenia|Armenian;Georgia|Georgian;Mongolia|Mongolian;Ethiopia|Amharic;Kenya|Swahili;Afghanistan|Pashto;Malaysia|Malay;Lithuania|Lithuanian;Latvia|Latvian;Estonia|Estonian"""


# Two in-context examples per relation (subjects not in the dataset) so base models answer
# in-line instead of drifting into quiz format.
SHOTS = {
    "capital": [("Fiji", "Suva"), ("Bhutan", "Thimphu")],
    "city_country": [("Nagoya", "Japan"), ("Seattle", "the United States")],
    "author": [("Little Women", "Louisa May Alcott"), ("Ivanhoe", "Walter Scott")],
    "landmark": [("Tower of London", "England"), ("Golden Pavilion", "Japan")],
    "founder": [("Dropbox", "Drew Houston"), ("Reddit", "Steve Huffman")],
    "language": [("Chile", "Spanish"), ("Austria", "German")],
}


def make_prompt(rel, subj):
    shots = "".join(TEMPLATES[rel].format(s) + " " + a + ".\n" for s, a in SHOTS[rel])
    return shots + TEMPLATES[rel].format(subj)


def _parse(blob):
    return [tuple(x.split("|")) for x in blob.split(";")]


def all_facts():
    out = []
    for rel, blob in [("capital", CAPITALS), ("city_country", CITIES), ("author", AUTHORS),
                      ("landmark", LANDMARKS), ("founder", FOUNDERS), ("language", LANGUAGES)]:
        for subj, ans in _parse(blob):
            out.append({"relation": rel, "subject": subj, "answer": ans,
                        "prompt": make_prompt(rel, subj)})
    return out


if __name__ == "__main__":
    fs = all_facts()
    from collections import Counter
    print(len(fs), Counter(f["relation"] for f in fs))
