import pandas as pd
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import time
import os
import requests
from math import radians, sin, cos, sqrt, atan2
from property_management.models import *
from contract_management.models import *
from django.contrib.gis.geos import Point


GOOGLE_API_KEY = "AIzaSyCN8C54-DsOEp16o51kd9ssUvlOGlw-gAw"


# geolocator = Nominatim(user_agent="GeoDistanceApp")

# def geocode_address(manager):
#     full_address = f"{manager['address']}, {manager['city']}, {manager['state']}"
#     try:
#         location = geolocator.geocode(full_address, timeout=10, country_codes="us")
#         time.sleep(1.5)  # Respect API rate limits
#         if location:
#             return location.latitude, location.longitude
#     except Exception as e:
#         print(f"Error geocoding '{full_address}': {e}")
#     return None, None



def geocode_address(full_address):
    # full_address = f"{manager['address']}, {manager['city']}, {manager['state']}"
    print(f"🔍 Geocoding: {full_address}")

    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {
        "address": full_address,
        "key": GOOGLE_API_KEY
    }

    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data["status"] == "OK":
            location = data["results"][0]["geometry"]["location"]
            return location["lat"], location["lng"]
        else:
            print(f"Geocoding failed: {data['status']}")
    except Exception as e:
        print(f"Exception: {e}")

    return None, None



def calculate_manager_distances(output_excel="manager_distances.xlsx"):

    associations = {
    "Ashwood Springs": (33.768958, -84.5000982),
    "Kimberly Manor": (33.7079483, -84.5206043),
    "Bradford Crossing ": (33.5252684, -84.2630171),
    "Teamon Point": (33.2359188, -84.30697359999999)
    }
    
    managers = [
    {"name": "Quinn,Anne", "address": "4730 Agate Drive", "city": "Alpharetta", "state": "GA"},
    {"name": "Creswell,Memrie W", "address": "4020 Martel Drive", "city": "Cumming", "state": "GA"},
    {"name": "Jewell,Margaret", "address": "304 Cobblestone Trail", "city": "Dallas", "state": "GA"},
    {"name": "Stone,Ian", "address": "616 Grecken Green", "city": "Peachtree City", "state": "GA"},
    {"name": "Martin,Beverly", "address": "260 Providence Dr.", "city": "Covington", "state": "GA"},
    {"name": "Mooney,Sarah W", "address": "2573 North Arbor Tr", "city": "Marietta", "state": "GA"},
    {"name": "Sayers,Leslie W", "address": "218 Pickets Row", "city": "Peachtree City", "state": "GA"},
    {"name": "Thurmond,Robin L", "address": "6028 Harbour Mist Drive", "city": "FLOWERY BRANCH", "state": "GA"},
    {"name": "Brown,Jennifer", "address": "230 E. Ponce de Leon", "city": "Decatur", "state": "GA"},
    {"name": "Foley,Tamara K", "address": "4726 Westchester Ct", "city": "Peachtree Corners", "state": "GA"},
    {"name": "Federico,Kevin", "address": "203 Hunterian Place", "city": "Newnan", "state": "GA"},
    {"name": "Jerral,Eric J", "address": "6354 Century Park Pl", "city": "Mableton", "state": "GA"},
    {"name": "Stavas,Carrie A", "address": "3180 Rocky Brook Dr", "city": "Alpharetta", "state": "GA"},
    {"name": "Caffrey,Carolyn E", "address": "2951 Satellite BLVD", "city": "Duluth", "state": "GA"},
    {"name": "Traylor,Skye", "address": "3607 Lake Estates Way", "city": "Atlanta", "state": "GA"},
    {"name": "Carter,Danijela", "address": "2925 Chadbourne Trl", "city": "Alpharetta", "state": "GA"},
    {"name": "Peebles,Shaunta N", "address": "2664 Dunhaven Ct", "city": "Snellville", "state": "GA"},
    {"name": "Bonner,Elysia S", "address": "1392 Bentwater Drive", "city": "Acworth", "state": "GA"},
    {"name": "Savoy,Ashley", "address": "1934 Grandview Ave Nw", "city": "Atlanta", "state": "GA"},
    {"name": "Mortimer,Jennifer", "address": "3725 Montebello Parkway", "city": "CUMMING", "state": "GA"},
    {"name": "Toye,Frank", "address": "193 Lake Forrest Ln", "city": "Atlanta", "state": "GA"},
    {"name": "Daniel,Melody", "address": "4121 Mars Bay", "city": "Acworth", "state": "GA"},
    {"name": "Unger,Alcione", "address": "5205 Beecham Court", "city": "Suwanee", "state": "GA"},
    {"name": "Brown,Patricia", "address": "6485 Yellow Birch Street", "city": "Cumming", "state": "GA"},
    {"name": "Roberts,James K", "address": "634 Hansell Street", "city": "Atlanta", "state": "GA"},
    {"name": "Wiernek,Katie", "address": "1061 Bradshaw Estates Dr.", "city": "Canton", "state": "GA"},
    {"name": "Groff,Jonathan", "address": "6138 Pisgah Rd SW", "city": "Mableton", "state": "GA"},
    {"name": "Campbell,Catherine", "address": "1401 W. Paces Ferry Rd", "city": "Atlanta", "state": "GA"},
    {"name": "Channell,Latasha", "address": "1293 Halter Lane", "city": "LITHONIA", "state": "GA"},
    {"name": "Gaines,David J", "address": "1312 Crestwood Lane", "city": "Atlanta", "state": "GA"},
    {"name": "Philidor,Audra", "address": "5452 Glen Haven Dr", "city": "Atlanta", "state": "GA"},
    {"name": "Malkin,Emily B", "address": "2543 Bradford Square NE", "city": "Atlanta", "state": "GA"},
    {"name": "Brown,Candis", "address": "73 Osprey Overlook Dr", "city": "Braselton", "state": "GA"},
    {"name": "Phillips,Jennifer", "address": "5202 Granada Trail", "city": "Locust Grove", "state": "GA"},
    {"name": "Hall,Toccara", "address": "4860 Bald Eagle Way", "city": "Douglasville", "state": "GA"},
    {"name": "Stubbs,Gina", "address": "3649 Peachtree Rd., NE", "city": "Atlanta", "state": "GA"},
    {"name": "Murdock,Sylwia", "address": "427 Rising Star Rd", "city": "Brooks", "state": "GA"},
    {"name": "Teasley,Christin M", "address": "3610 Treeridge Parkway", "city": "Alpharetta", "state": "GA"},
    {"name": "Leazer,Tamara", "address": "1454 Casual Ridge Run", "city": "Loganville", "state": "GA"},
    {"name": "Jimenez,Liza Marie", "address": "703 Sterling Reserve", "city": "Canton", "state": "GA"},
    {"name": "Stephenson,Ashley L", "address": "164 Gold Leaf Ter.", "city": "Dawsonville", "state": "GA"},
    {"name": "Bailey,Katrina W", "address": "621 Darnell Rd", "city": "Canton", "state": "GA"},
    {"name": "Blake,Christopher E", "address": "106 Dillons Ridge Rd", "city": "Morganton", "state": "GA"},
    {"name": "Reed,Katya E", "address": "160 Chastain Way", "city": "Newnan", "state": "GA"},
    {"name": "Bush,Vanessa", "address": "2870 Lakeshore Dr", "city": "Atlanta", "state": "GA"},
    {"name": "Miller,Kristie D", "address": "3774 Saddle Bag Ct", "city": "Dacula", "state": "GA"},
    {"name": "Bryant,Rachel K", "address": "23 Park Court Se", "city": "Cartersville", "state": "GA"},
    {"name": "Fields,Ioana", "address": "779 michael lee", "city": "Lawrenceville", "state": "GA"},
    {"name": "Spears,Kimberly S", "address": "5277 Weslock Ct", "city": "Norcross", "state": "GA"},
    {"name": "Bertin,Sheila", "address": "417 Glenwood Way", "city": "Stockbridge", "state": "GA"},
    {"name": "Baadshaug,Jenna L", "address": "103 Reflections Pointe", "city": "Fayetteville", "state": "GA"},
    {"name": "Young,Jeremy D", "address": "6615 Sienna Ct", "city": "Peachtree Corners", "state": "GA"},
    {"name": "Russell,Christina A", "address": "4933 Preswick Ct NE", "city": "Marietta", "state": "GA"},
    {"name": "Moye,George R", "address": "2083 Somervale Ct NE", "city": "Brookhaven", "state": "GA"},
    {"name": "Fong,Holly S", "address": "3722 Lake Edge Dr", "city": "Suwanee", "state": "GA"},
    {"name": "Smith,Bailee S", "address": "2345 Blacksnake Road", "city": "Mt Airy", "state": "GA"},
    {"name": "Coles,Erica M", "address": "5429 The Vyne Ave", "city": "Atlanta", "state": "GA"},
    {"name": "Luaces,Rachel E", "address": "5065 Sand Wedge", "city": "Kennesaw", "state": "GA"},
    {"name": "Murillo,Urania A", "address": "1581 Edgeley Way", "city": "Lawrenceville", "state": "GA"},
    {"name": "Melendez,Reinaldo", "address": "3347 Freedom", "city": "Kennesaw", "state": "GA"},
    {"name": "Oswald,Lisa M", "address": "1876 Copper Mill Circle", "city": "Buford", "state": "GA"},
    {"name": "Wilson,Tari I", "address": "1015 Boulevard Se Apt 278", "city": "Atlanta", "state": "GA"},
    {"name": "Videki,Amanda L", "address": "1036 Victory Dr SW", "city": "Atlanta", "state": "GA"},
    {"name": "Meloro,Anthony F", "address": "4230 Gunnin Rd", "city": "Peachtree Corners", "state": "GA"},
    {"name": "Crutchfield,Kelly M", "address": "5308 Burdock Creek NW", "city": "Acworth", "state": "GA"},
    {"name": "Cooke,Tonya M", "address": "581 Summit Pt", "city": "Canton", "state": "GA"},
    {"name": "Yehudah,Davquatyah", "address": "541 10th", "city": "Atlanta", "state": "GA"},
    {"name": "Gill,Sybil U", "address": "998 REDFORD DRIVE SE", "city": "Atlanta", "state": "GA"}
    ]


    
    results = []

    for manager in managers:
        name = manager["name"]
        address = manager["address"]
        lat = manager.get("lat")
        lon = manager.get("lon")

        # Geocode if lat/lon not provided
        if lat is None or lon is None:
            lat, lon = geocode_address(manager)
            if lat is None:
                print(f"Skipping {name} - failed to geocode.")
                continue

        # Compute distances
        row = {"manager": name, "manager_address": address}
        for assoc_name, assoc_coords in associations.items():
            distance = geodesic((lat, lon), assoc_coords).miles
            row[f"distance_from_{assoc_name}"] = round(distance, 2)

        results.append(row)

    df = pd.DataFrame(results)

    project_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(project_dir, "..", "..", "new_manager_distances.xlsx")
    df.to_excel(output_path, index=False)

    print(f"Excel file saved at: {os.path.abspath(output_path)}")

    return df



def add_association_board() :
    data = [
	{
		"association_name" : "Presidential Valley",
		"assoc_code" : "999",
		"user_name" : "George Washington",
		"user_email" : "george.washington@vantaca.com"
	},
	{
		"association_name" : "Presidential Valley",
		"assoc_code" : "999",
		"user_name" : "George Washington",
		"user_email" : "george.washington@vantaca.com"
	},
	{
		"association_name" : "Riversong Unit Owners Association, Inc.  2-29-24",
		"assoc_code" : "1584",
		"user_name" : "JENNI ADAMS",
		"user_email" : "jennimadams@gmail.com"
	},
	{
		"association_name" : "Provenance At Sandy Springs Townhome Association, Inc.",
		"assoc_code" : "1807",
		"user_name" : "KENNETH R. PERIMAN",
		"user_email" : "kenperimanprovenance@gmail.com"
	},
	{
		"association_name" : "Trammel Ridge Community Association, Inc",
		"assoc_code" : "1682",
		"user_name" : "ANTHONY CIANCIOLA",
		"user_email" : "cianciolat@yahoo.com"
	},
	{
		"association_name" : "Post Oak Glen Homeowners Association Inc",
		"assoc_code" : "1980",
		"user_name" : "WES GOODMAN",
		"user_email" : "wesgoodman63@gmail.com"
	},
	{
		"association_name" : "Woodland Views Townhome Association Inc  2-29-24",
		"assoc_code" : "1981",
		"user_name" : "Monica",
		"user_email" : "monicaumesh1@gmail.com"
	},
	{
		"association_name" : "Kress Lofts Homeowners Association Inc",
		"assoc_code" : "1953",
		"user_name" : "Dan York",
		"user_email" : "dyork78@icloud.com"
	},
	{
		"association_name" : "Churchill Property Owners Association Inc  12-31-23",
		"assoc_code" : "2244",
		"user_name" : "John P. Purtell",
		"user_email" : "johnpurtell@hotmail.com"
	},
	{
		"association_name" : "Rayne Plantation Property Owners Association Inc",
		"assoc_code" : "2279",
		"user_name" : "Jamie P. Ferguson",
		"user_email" : "jamie@safewaylogisticsus.com"
	},
	{
		"association_name" : "Stonebridge Property Owners Association Inc",
		"assoc_code" : "2293",
		"user_name" : "Corey Lytle",
		"user_email" : "coreyandbecca@gmail.com"
	},
	{
		"association_name" : "Stonebridge II Owners Association Inc",
		"assoc_code" : "2294",
		"user_name" : "Cat Holladay",
		"user_email" : "cholladay@68ventures.com"
	},
	{
		"association_name" : "Churchill Downs Condominium Owners Association Inc   12-31-24",
		"assoc_code" : "2238",
		"user_name" : "Eagle Heritage Properties, LLC",
		"user_email" : "blindsey@lincollc.net"
	},
	{
		"association_name" : "Audubon Property Owners Association Inc",
		"assoc_code" : "2229",
		"user_name" : "Jason Roten",
		"user_email" : "aviatorndt@gmail.com"
	},
	{
		"association_name" : "1898 Wycliff Condominium Association, Inc",
		"assoc_code" : "571",
		"user_name" : "JONATHAN LACROSSE",
		"user_email" : "jwlacrosse@gmail.com"
	},
	{
		"association_name" : "Brushworks Condominium Association, Inc.",
		"assoc_code" : "916",
		"user_name" : "ALLEN GLICK",
		"user_email" : "ARIFF.GLICK@GMAIL.COM"
	},
	{
		"association_name" : "Muirfield Village Condominium Association, Inc.",
		"assoc_code" : "995",
		"user_name" : "PETRINA MARTIN",
		"user_email" : "nunny315@icloud.com"
	},
	{
		"association_name" : "Muirfield Property Owners Association, Inc.",
		"assoc_code" : "996",
		"user_name" : "Susan Hampson",
		"user_email" : "susie.hampson@yahoo.com"
	},
	{
		"association_name" : "Bridgetowne Community Association Inc",
		"assoc_code" : "1669",
		"user_name" : "SARA CROSS",
		"user_email" : "scc105@gmail.com"
	},
	{
		"association_name" : "Tuxford Homeowners Association, Inc",
		"assoc_code" : "460",
		"user_name" : "Louis Gray (Patrick)",
		"user_email" : "l.patrick.gray.iv@gmail.com"
	},
	{
		"association_name" : "Reserve At Celebration Village Condominium Association, Inc.",
		"assoc_code" : "1774",
		"user_name" : "JAMES JOSEPH KELLY KELLY",
		"user_email" : "kelly.jim1932@gmail.com"
	},
	{
		"association_name" : "McGinnis Reserve Community Association Inc",
		"assoc_code" : "1013",
		"user_name" : "Thomas J Weimer",
		"user_email" : "board@mcginnisreserve.com"
	},
	{
		"association_name" : "Clarkstone Village Homeowners Association, Inc.",
		"assoc_code" : "1148",
		"user_name" : "Amy Asevedo",
		"user_email" : "edenwellnessrecovery@gmail.com"
	},
	{
		"association_name" : "Evergreen Community Association, Inc.  11-30-24",
		"assoc_code" : "759",
		"user_name" : "Nancy Mauldin",
		"user_email" : "cooperriley2017@gmail.com"
	},
	{
		"association_name" : "Gant Quarters Millbrook Farm Hoa",
		"assoc_code" : "1569",
		"user_name" : "MICHAEL STALEY",
		"user_email" : "michael@cmresidential.com"
	},
	{
		"association_name" : "Crossville Commons Condominium Association., Inc.",
		"assoc_code" : "1643",
		"user_name" : "BRAVESTONE PROPERTIES LLC",
		"user_email" : "IanKowalski@msn.com"
	},
	{
		"association_name" : "Cambridge Walk At Scufflegrit Homeowners Association, Inc.",
		"assoc_code" : "1468",
		"user_name" : "CRAIG J KELLY",
		"user_email" : "ckelly838@yahoo.com"
	},
	{
		"association_name" : "Town Village II Owners Association",
		"assoc_code" : "1665",
		"user_name" : "Robert Heidel",
		"user_email" : "rheidel@gmhcommunities.com"
	},
	{
		"association_name" : "Silveroak Hoa",
		"assoc_code" : "1738",
		"user_name" : "JULIE STEEN",
		"user_email" : "jjbsus@yahoo.com"
	},
	{
		"association_name" : "Heights At Spring Road Condominium Association Inc",
		"assoc_code" : "1748",
		"user_name" : "DANISH BHIMANI",
		"user_email" : "danish@spring-heights.org"
	},
	{
		"association_name" : "Laurel Canyon Community Association Inc",
		"assoc_code" : "2011",
		"user_name" : "JEREMY WARNER",
		"user_email" : "warnerjeremy@att.net"
	},
	{
		"association_name" : "Estates At Brooke Park Homeowners Association Inc",
		"assoc_code" : "1599",
		"user_name" : "Katie DICKS",
		"user_email" : "Kathleenvd514@gmail.com"
	},
	{
		"association_name" : "Charlton Forge Homeowners Association Inc",
		"assoc_code" : "1844",
		"user_name" : "JODY TRAYLOR",
		"user_email" : "jody@jodylynnphoto.com"
	},
	{
		"association_name" : "Willow Creek Swim And Tennis Association  12-31-24",
		"assoc_code" : "1411",
		"user_name" : "GLENN PAGE",
		"user_email" : "gmpage61@gmail.com"
	},
	{
		"association_name" : "Fairmont Homeowners Association, Inc.",
		"assoc_code" : "1605",
		"user_name" : "Jaysarathi Munuswamy",
		"user_email" : "jaysarathi18@gmail.com"
	},
	{
		"association_name" : "Paden Cove Homeowners Association, Inc.",
		"assoc_code" : "961",
		"user_name" : "Sharvon Renee Warren",
		"user_email" : "sharvonwarren@gmail.com"
	},
	{
		"association_name" : "Apple Pie Ridge Homeowners Association  12-31-23",
		"assoc_code" : "1674",
		"user_name" : "Dan Carter",
		"user_email" : "rdancarter@windstream.net"
	},
	{
		"association_name" : "Ivy Creek Townhome Association Inc",
		"assoc_code" : "1007",
		"user_name" : "Azeem E Lasi",
		"user_email" : "azeem.lasi@gmail.com"
	},
	{
		"association_name" : "Riveredge Landing Homeowners Association, Inc.",
		"assoc_code" : "855",
		"user_name" : "Bobby Hunter",
		"user_email" : "bobbyhunter001@gmail.com"
	},
	{
		"association_name" : "Champions View Community Association, Inc.  5-31-23",
		"assoc_code" : "868",
		"user_name" : "ROB PIPPINS",
		"user_email" : "rob.pippins@gmail.com"
	},
	{
		"association_name" : "Fall Creek Homeowners Assocation Inc",
		"assoc_code" : "2057",
		"user_name" : "DANNY BIRTHWRIGHT",
		"user_email" : "danville@hotmail.com"
	},
	{
		"association_name" : "Arbors At Sugarloaf Condominium Association",
		"assoc_code" : "982",
		"user_name" : "Ja'Nith S Dudley",
		"user_email" : "jdudley.aslboard@gmail.com"
	},
	{
		"association_name" : "The Walk At Legacy Condominium Association, Inc.  12-31-24",
		"assoc_code" : "1730",
		"user_name" : "MONICA RANEY",
		"user_email" : "monicarenar@gmail.com"
	},
	{
		"association_name" : "Park Place South Community Association Inc",
		"assoc_code" : "274",
		"user_name" : "Carl Jefferson",
		"user_email" : "carlcjefferson@aol.com"
	},
	{
		"association_name" : "Oakview Townhome Association",
		"assoc_code" : "1652",
		"user_name" : "BRIAN MOELLERING",
		"user_email" : "brian_moellering@yahoo.com"
	},
	{
		"association_name" : "Dogwood Court, A Condominium, Inc.",
		"assoc_code" : "882",
		"user_name" : "Mike Simpson",
		"user_email" : "mike@aap2000.com"
	},
	{
		"association_name" : "Southlake Business Association, Inc.",
		"assoc_code" : "2006",
		"user_name" : "PARADE HOME BUILDERS",
		"user_email" : "moizf@bellsouth.net"
	},
	{
		"association_name" : "Southlake Townhomes Owners Association Inc.",
		"assoc_code" : "2039",
		"user_name" : "Ted Allen",
		"user_email" : "tedallen1948@gmail.com"
	},
	{
		"association_name" : "Chase Plantation Third Sector Homeowners Association Inc",
		"assoc_code" : "1832",
		"user_name" : "LAURA LENOIR",
		"user_email" : "talidog7845@gmail.com"
	},
	{
		"association_name" : "Woodland Village Condominium Association Inc",
		"assoc_code" : "2095",
		"user_name" : "ROBERT LAWLER",
		"user_email" : "Robertlawler50@gmail.com"
	},
	{
		"association_name" : "2500 Peachtree Condominium Association, Inc.",
		"assoc_code" : "447",
		"user_name" : "Jeff Melcher",
		"user_email" : "jwmf12b@gmail.com"
	},
	{
		"association_name" : "Charleston Ridge Ph 3 Property Owners Association Inc",
		"assoc_code" : "2243",
		"user_name" : "Robert Echols",
		"user_email" : "r.echols@outlook.com"
	},
	{
		"association_name" : "Rosefield Owners Association Inc  2-28-2023",
		"assoc_code" : "2283",
		"user_name" : "Karen Singleton",
		"user_email" : "karensingleton@kw.com"
	},
	{
		"association_name" : "The Woodlands At Saraland Phase Three Owners Association Inc   2-28-2023",
		"assoc_code" : "2311",
		"user_name" : "Todd Harlow",
		"user_email" : "harlowt9@gmail.com"
	},
	{
		"association_name" : "Sweetgrass Estates Owners Association Inc  1-8-2023",
		"assoc_code" : "2287",
		"user_name" : "Kristyn Nolan",
		"user_email" : "noellepottery@gmail.com"
	},
	{
		"association_name" : "Blueberry Hill Homeowners Association Inc  1-31-2023",
		"assoc_code" : "2235",
		"user_name" : "Barry Lattie",
		"user_email" : "barry.lattie@gmail.com"
	},
	{
		"association_name" : "Chaparral Owners Association Inc  6-30-23",
		"assoc_code" : "2242",
		"user_name" : "Sybreana Williams",
		"user_email" : "careerlady17@gmail.com"
	},
	{
		"association_name" : "Colleton Place Owners Association Inc  12-31-2022",
		"assoc_code" : "2246",
		"user_name" : "Kenneth Powel",
		"user_email" : "preacher_cog@yahoo.com"
	},
	{
		"association_name" : "The Woodlands At Saraland Property Owners Association Inc 1-31-2023",
		"assoc_code" : "2310",
		"user_name" : "Roger Pettis Wilson",
		"user_email" : "rwpettis71@gmail.com"
	},
	{
		"association_name" : "Villas At Point Clear Property Owners Association Inc",
		"assoc_code" : "2302",
		"user_name" : "Teddy Winstead",
		"user_email" : "ted@winstead.net"
	},
	{
		"association_name" : "Bayview II Condo Owners Associaton Inc",
		"assoc_code" : "2231",
		"user_name" : "David Boyett",
		"user_email" : "dboyett3@icloud.com"
	},
	{
		"association_name" : "The Cottages At Point Clear Condominium Owners Association Inc  9-30-23",
		"assoc_code" : "2248",
		"user_name" : "Gerald Parton",
		"user_email" : "partong@bellsouth.net"
	},
	{
		"association_name" : "Park's Edge Owners Association Inc",
		"assoc_code" : "2275",
		"user_name" : "John C Gillihan",
		"user_email" : "CGilli21@gmail.com"
	},
	{
		"association_name" : "The Village Of Tannin Association Inc",
		"assoc_code" : "2303",
		"user_name" : "Lisa Person",
		"user_email" : "LPerson567@gmail.com"
	},
	{
		"association_name" : "The Peninsula Property Owners Association Phase One Inc",
		"assoc_code" : "2277",
		"user_name" : "Thomas Davis",
		"user_email" : "thomasdavisiii@icloud.com"
	},
	{
		"association_name" : "Seasons At Pendergrass Community Association Inc  5-31-24",
		"assoc_code" : "1320",
		"user_name" : "Qarra Marshall",
		"user_email" : "qarramarshall@gmail.com"
	},
	{
		"association_name" : "Brookhollow Village Townhomes Association Inc",
		"assoc_code" : "2160",
		"user_name" : "TAMEKA BLACK",
		"user_email" : "tamekabblack@gmail.com"
	},
	{
		"association_name" : "Mountain Oaks Community Association Inc.",
		"assoc_code" : "1471",
		"user_name" : "RICHARD ROSE",
		"user_email" : "richardr_im@yahoo.com"
	},
	{
		"association_name" : "Shaw Lake Homeowners Association, Inc",
		"assoc_code" : "2114",
		"user_name" : "LUIS ALVA",
		"user_email" : "alvalaj@gmail.com"
	},
	{
		"association_name" : "Terraces Of Dunwoody Condominium Association Inc",
		"assoc_code" : "234",
		"user_name" : "SHANNON QUINN",
		"user_email" : "adf122@aol.com"
	},
	{
		"association_name" : "Ashford Chase Homeowners Assn  Inc",
		"assoc_code" : "1794",
		"user_name" : "Cole Jacobs",
		"user_email" : "cole.jacobs1011@gmail.com"
	},
	{
		"association_name" : "Oxford Court Of Naples Condominium Association, Inc  12-31-2022",
		"assoc_code" : "2191",
		"user_name" : "SANDRA BROWNLEE-FOX",
		"user_email" : "SBF353@GMAIL.COM"
	},
	{
		"association_name" : "River Mansions Property Owners Association, Inc.",
		"assoc_code" : "536",
		"user_name" : "Michael Lapread",
		"user_email" : "m.lapread@att.net"
	},
	{
		"association_name" : "Asian Square Condominium Association Inc",
		"assoc_code" : "2135",
		"user_name" : "Yen Trinh",
		"user_email" : "YTRINH99@GMAIL.COM"
	},
	{
		"association_name" : "Medlock Corners Townhome Association, Inc",
		"assoc_code" : "698",
		"user_name" : "Tinikia Jones",
		"user_email" : "Tljnikki@gmail.com"
	},
	{
		"association_name" : "Old Suwanee Crossing Homeowners Association, Inc.",
		"assoc_code" : "943",
		"user_name" : "Brian And Jennifer Cole",
		"user_email" : "brian_cole50@hotmail.com"
	},
	{
		"association_name" : "Bellewood Condominium Association, Inc.",
		"assoc_code" : "1152",
		"user_name" : "JERMANI THOMPSON",
		"user_email" : "hurricane1994@yahoo.com"
	},
	{
		"association_name" : "Hampton Ridge Homeowners Association Inc  11-30-23",
		"assoc_code" : "808",
		"user_name" : "Stephen Michael Klein Klein",
		"user_email" : "klein_steve@yahoo.com"
	},
	{
		"association_name" : "Highcroft HOA",
		"assoc_code" : "1442",
		"user_name" : "CHERYL GILMORE",
		"user_email" : "amasam@comcast.net"
	},
	{
		"association_name" : "Arbors At Silver Trail Homeowners Association Inc.",
		"assoc_code" : "1525",
		"user_name" : "Patrick Brooks",
		"user_email" : "pbrooks@geosamatl.com"
	},
	{
		"association_name" : "Virginia Place Townhome Association Inc   6-30-25",
		"assoc_code" : "1459",
		"user_name" : "Karley Mitchell",
		"user_email" : "karleymitchell.vphoa@gmail.com"
	},
	{
		"association_name" : "Ivey Place On The Park Homeowners Association Inc",
		"assoc_code" : "1026",
		"user_name" : "Scott Procopio",
		"user_email" : "sprocopio@gmail.com"
	},
	{
		"association_name" : "Gates At Bouldercrest UOA Inc  1-31-2023",
		"assoc_code" : "804",
		"user_name" : "Tory Tucker",
		"user_email" : "tory1906@yahoo.com"
	},
	{
		"association_name" : "Paces Green Community Association Inc  6-30-23",
		"assoc_code" : "1734",
		"user_name" : "JUSTIN PIERCE",
		"user_email" : "jpierce0309@gmail.com"
	},
	{
		"association_name" : "Village Park Homeowners Association Inc",
		"assoc_code" : "1526",
		"user_name" : "RONALD MILLER",
		"user_email" : "ronaldmillerii@yahoo.com"
	},
	{
		"association_name" : "Main Street Commons HOA",
		"assoc_code" : "389",
		"user_name" : "Errol Mitchell",
		"user_email" : "sesmitchell@gmail.com"
	},
	{
		"association_name" : "Sawgrass Estates Neighborhood Association Inc",
		"assoc_code" : "1530",
		"user_name" : "MILLETTE D. MILLER",
		"user_email" : "miller.millette@gmail.com"
	},
	{
		"association_name" : "The Cove Condominium Association Inc  12-31-23",
		"assoc_code" : "1879",
		"user_name" : "DONNA ACKERMAN",
		"user_email" : "donnadtr@gmail.com"
	},
	{
		"association_name" : "100 Bancroft Condominium Owners Association Inc  7-31-23",
		"assoc_code" : "2230",
		"user_name" : "Janice Buffler",
		"user_email" : "janice.l.buffler@gmail.com"
	},
	{
		"association_name" : "Arnold Place Association Inc  6-30-24",
		"assoc_code" : "2228",
		"user_name" : "CHD Properties LLC",
		"user_email" : "Topherz61@aol.com"
	},
	{
		"association_name" : "Hermitage Condominium Association Inc",
		"assoc_code" : "1930",
		"user_name" : "Sara",
		"user_email" : "saraebeauchamp@gmail.com"
	},
	{
		"association_name" : "Charmont Single Family Homeowners Association Inc  9-30-23",
		"assoc_code" : "2239",
		"user_name" : "Tim Ashley",
		"user_email" : "timau95@gmail.com"
	},
	{
		"association_name" : "Willow Pointe Owners Association Inc  8-31-23",
		"assoc_code" : "2318",
		"user_name" : "Cheryl T Raley",
		"user_email" : "cherylraley@gmail.com"
	},
	{
		"association_name" : "The Cottages Of Portico Condominium Owners Association Inc  9-30-23",
		"assoc_code" : "2247",
		"user_name" : "CHaley",
		"user_email" : "Chaley@haleydevelopment.com"
	},
	{
		"association_name" : "Magnolia Beach Townhomes Owners Association Inc",
		"assoc_code" : "2268",
		"user_name" : "Suzette Walker",
		"user_email" : "fairhopemagnoliabeach@gmail.com"
	},
	{
		"association_name" : "The Retreat At Tiawasee Property Owners Association Inc",
		"assoc_code" : "2285",
		"user_name" : "Kevin Harle",
		"user_email" : "hkharle@msn.com"
	},
	{
		"association_name" : "Woodlawn Phase Two Property Owners Association Inc  1-31-23",
		"assoc_code" : "2309",
		"user_name" : "nhausman",
		"user_email" : "nhausman@hargrove-epc.com"
	},
	{
		"association_name" : "Kedron Falls Townhome Owners Association Inc.",
		"assoc_code" : "1386",
		"user_name" : "JON ESTHER",
		"user_email" : "leaharwell@yahoo.com"
	},
	{
		"association_name" : "Overlook At Old Atlanta Condominium Association Inc.",
		"assoc_code" : "2053",
		"user_name" : "Deborah Quinn",
		"user_email" : "dquinn719@verizon.net"
	},
	{
		"association_name" : "Overlook At Old Atlanta Homeowners Association Inc.",
		"assoc_code" : "2054",
		"user_name" : "Mike Jenks",
		"user_email" : "bmjnet@yahoo.com"
	},
	{
		"association_name" : "Sterling On The Lake Community Association Inc.",
		"assoc_code" : "857",
		"user_name" : "Erin Mundy",
		"user_email" : "emundy@augusta.edu"
	},
	{
		"association_name" : "Barony On Peachtree Condominium Association Inc",
		"assoc_code" : "1789",
		"user_name" : "JOSEPH MABRY",
		"user_email" : "MJOSD@ATT.NET"
	},
	{
		"association_name" : "Vinings Overlook Townhome Association Inc  2-28-25",
		"assoc_code" : "1611",
		"user_name" : "DIANA DENMARK",
		"user_email" : "seasiren320@gmail.com"
	},
	{
		"association_name" : "Enclave At Grant Park Homeowners Association, Inc",
		"assoc_code" : "433",
		"user_name" : "Eric Hill",
		"user_email" : "ehill111@comcast.net"
	},
	{
		"association_name" : "Park North Condominium Association, Inc",
		"assoc_code" : "517",
		"user_name" : "ZAN MALIK",
		"user_email" : "zan.malik@yahoo.com"
	},
	{
		"association_name" : "Villa Royale Condominium Association, Inc  7-31-24",
		"assoc_code" : "1779",
		"user_name" : "STILLWOOD VENTURES LLC",
		"user_email" : "c2atl@yahoo.com"
	},
	{
		"association_name" : "Colony Park Citihomes Master Condominium Association Inc",
		"assoc_code" : "1407",
		"user_name" : "Billy Marvin",
		"user_email" : "board@colonypark2.com"
	},
	{
		"association_name" : "Somerset Homeowners Association, Inc.",
		"assoc_code" : "354",
		"user_name" : "David Forbes",
		"user_email" : "david@davidforbes.us"
	},
	{
		"association_name" : "The Enclave At Grandview  Homeowners Association, Inc.",
		"assoc_code" : "1656",
		"user_name" : "JEFFREY WHITING",
		"user_email" : "jwhiting46@gmail.com"
	},
	{
		"association_name" : "The Park Condominium Homeowners Association Inc",
		"assoc_code" : "1602",
		"user_name" : "SUN Y CHOI",
		"user_email" : "alexchoi1992@gmail.com"
	},
	{
		"association_name" : "Kimball Farms Community Association Inc",
		"assoc_code" : "2010",
		"user_name" : "WILLIAM DAGHER",
		"user_email" : "williamcedars@outlook.com"
	},
	{
		"association_name" : "Newbury Village Homeowners Association, Inc.",
		"assoc_code" : "924",
		"user_name" : "Ann K. Crow",
		"user_email" : "akcrow72@gmail.com"
	},
	{
		"association_name" : "Park Place South Single Family Homeowners Assn Inc",
		"assoc_code" : "1332",
		"user_name" : "Myesha Jashemia Ward",
		"user_email" : "myesha.ward@me.com"
	},
	{
		"association_name" : "Glenridge Commons Homeowners Association Inc",
		"assoc_code" : "2094",
		"user_name" : "Richard Wright Jr",
		"user_email" : "rhw58535@comcast.net"
	},
	{
		"association_name" : "Westbury Square Townhouses Condominium Association Inc",
		"assoc_code" : "270",
		"user_name" : "MARK FREITAG",
		"user_email" : "mfreitag.apf@comcast.net"
	},
	{
		"association_name" : "Miller Trace Townhome Association, Inc.",
		"assoc_code" : "381",
		"user_name" : "HOYT SILVA YAMAUCHI",
		"user_email" : "hoytsilva@gmail.com"
	},
	{
		"association_name" : "Arbor Bridge Homeowners Civic And Recreation Association, Inc",
		"assoc_code" : "494",
		"user_name" : "Joshua P Cooper",
		"user_email" : "jcnicooper@gmail.com"
	},
	{
		"association_name" : "River Falls Community Association Inc",
		"assoc_code" : "1505",
		"user_name" : "WILLIAM MATTHEIS",
		"user_email" : "wjmctdog_1000@yahoo.com"
	},
	{
		"association_name" : "Essex House Condominium Association, Inc.     6-30-25",
		"assoc_code" : "1094",
		"user_name" : "KATHRYN PAYNE",
		"user_email" : "lark.payne@gmail.com"
	},
	{
		"association_name" : "Point Satellite Condominium Association Inc",
		"assoc_code" : "1240",
		"user_name" : "Dave Zhang",
		"user_email" : "dave@ventureprops.com"
	},
	{
		"association_name" : "Enclave At Park Ridge Homeowners Association, Inc.  12-31-23",
		"assoc_code" : "1086",
		"user_name" : "WARREN D SMITH",
		"user_email" : "wsmith8889@yahoo.com"
	},
	{
		"association_name" : "The Preserve Homeowners Association, Inc.",
		"assoc_code" : "1577",
		"user_name" : "MITCH IRBY",
		"user_email" : "mitchirby@comcast.net"
	},
	{
		"association_name" : "Chattahoochee Run Community Association Inc  7-31-23",
		"assoc_code" : "2110",
		"user_name" : "DANIEL PITTMAN",
		"user_email" : "dan.pittman@outlook.com"
	},
	{
		"association_name" : "Seneca Farms Homeowners Association, Inc.",
		"assoc_code" : "392",
		"user_name" : "April Ragland",
		"user_email" : "alms49@hotmail.com"
	},
	{
		"association_name" : "Briarwood Field Owners Association, Inc.",
		"assoc_code" : "1095",
		"user_name" : "Jon Stroble",
		"user_email" : "jonathan.stroble@gmail.com"
	},
	{
		"association_name" : "Rolling Meadows Homeowners Association, Inc.",
		"assoc_code" : "805",
		"user_name" : "Timothy Capaldi",
		"user_email" : "tdcapaldi1983@yahoo.com"
	},
	{
		"association_name" : "Sycamore Square Condominium Association Inc",
		"assoc_code" : "1869",
		"user_name" : "RUSSELL HOGG",
		"user_email" : "russell.hogg@gmail.com"
	},
	{
		"association_name" : "Kerala Gardens Community Association Inc",
		"assoc_code" : "1963",
		"user_name" : "MyHome",
		"user_email" : "ryanj@myhomecommunities.us"
	},
	{
		"association_name" : "Greenwood Lofts Condoominium Association, Inc  12-31-23",
		"assoc_code" : "1344",
		"user_name" : "Theresa Lynn Teague",
		"user_email" : "tlti@bellsouth.net"
	},
	{
		"association_name" : "Centennial Park North Townhomes Association, Inc",
		"assoc_code" : "450",
		"user_name" : "Lisa Borders",
		"user_email" : "lisaborders@thelmbgroup.com"
	},
	{
		"association_name" : "Park Place South Condominium Association, Inc  12-31-2022",
		"assoc_code" : "402",
		"user_name" : "Kanika Greenlee",
		"user_email" : "kanikagreenlee@hotmail.com"
	},
	{
		"association_name" : "Machine Shop Lofts Condominium Association, Inc.",
		"assoc_code" : "991",
		"user_name" : "Kevin Sheldon",
		"user_email" : "kdsstskds@gmail.com"
	},
	{
		"association_name" : "Ivy Springs Townhome Oa",
		"assoc_code" : "1790",
		"user_name" : "JOE REDMOND",
		"user_email" : "REDDYROC22@GMAIL.COM"
	},
	{
		"association_name" : "Belmonte Hills Owners' Association Inc.",
		"assoc_code" : "1282",
		"user_name" : "MICHAEL W HINES",
		"user_email" : "michael589@outlook.com"
	},
	{
		"association_name" : "Sweetwater Homeowners Association, Inc",
		"assoc_code" : "2003",
		"user_name" : "ANTHONY ROBINSON",
		"user_email" : "antrob126@gmail.com"
	},
	{
		"association_name" : "Morningside Wood Hoa, Inc.",
		"assoc_code" : "791",
		"user_name" : "Michael Daly",
		"user_email" : "MDaly@theodbi.org"
	},
	{
		"association_name" : "M West II Homeowners Association 11-30-2022",
		"assoc_code" : "1186",
		"user_name" : "Quintin M McMillian",
		"user_email" : "mmcmillian76@gmail.com"
	},
	{
		"association_name" : "Prescott Ridge Condominium Association, Inc  5-31-23",
		"assoc_code" : "987",
		"user_name" : "MUSSIE WELDEMARIAM",
		"user_email" : "mussiesbahtu@gmail.com"
	},
	{
		"association_name" : "North Forke Plantation Homeowners Association",
		"assoc_code" : "1352",
		"user_name" : "TINA CANNON",
		"user_email" : "tina@northforkeplantation.com"
	},
	{
		"association_name" : "Princeton Crossing Homeowners Association Inc. 11-30-2022",
		"assoc_code" : "1287",
		"user_name" : "ANDRES VARGAS",
		"user_email" : "avargas240@gmail.com"
	},
	{
		"association_name" : "Cahaba Village Association, Inc.",
		"assoc_code" : "2030",
		"user_name" : "Bruce Houle",
		"user_email" : "bruceahoule@gmail.com"
	},
	{
		"association_name" : "Morningside Owners Association",
		"assoc_code" : "1705",
		"user_name" : "Michael Padalino",
		"user_email" : "padalino@uab.edu"
	},
	{
		"association_name" : "Morningside Owners Association",
		"assoc_code" : "1705",
		"user_name" : "Jan",
		"user_email" : "janpadalino@yahoo.com"
	},
	{
		"association_name" : "The Townes Of English Village Association, Inc.",
		"assoc_code" : "1717",
		"user_name" : "Dorothy J. Tayloe",
		"user_email" : "dtayloe@ingramnewhomes.com"
	},
	{
		"association_name" : "Grand Pointe Homeowners Association, Inc",
		"assoc_code" : "1927",
		"user_name" : "NICHOLAS SPRADLEY",
		"user_email" : "nspradley@gmail.com"
	},
	{
		"association_name" : "Deerfoot Pointe Homeowners Association Inc",
		"assoc_code" : "2022",
		"user_name" : "SCHERRI NIX",
		"user_email" : "deerfootpointeassttreasurer@yahoo.com"
	},
	{
		"association_name" : "Cornerstones At Oxmoor Valley Association, Inc",
		"assoc_code" : "1964",
		"user_name" : "LEON URBAITEL",
		"user_email" : "LEONURBAITEL@GMAIL.COM"
	},
	{
		"association_name" : "Reserve At The Highlands Homeowners Association Inc",
		"assoc_code" : "2009",
		"user_name" : "Nakia",
		"user_email" : "reserveathighlandscommittee@gmail.com"
	},
	{
		"association_name" : "Sangria Condominium Association, Inc.",
		"assoc_code" : "2033",
		"user_name" : "Citi Properties, LLC",
		"user_email" : "tcatalano@citiproperties.com"
	},
	{
		"association_name" : "River Glen Homeowners Association Inc",
		"assoc_code" : "1246",
		"user_name" : "Michelle Webster",
		"user_email" : "webster_michelle@rocketmail.com"
	},
	{
		"association_name" : "River Glen Homeowners Association Inc",
		"assoc_code" : "1246",
		"user_name" : "MICHELLE WEBSTER",
		"user_email" : "webster_michelle@rocketmail.com"
	},
	{
		"association_name" : "Abington Ridge Homeowners Association Inc",
		"assoc_code" : "1372",
		"user_name" : "BARRY LAWRENCE",
		"user_email" : "barrylaw74@bellsouth.net"
	},
	{
		"association_name" : "Brentwood Country Club Homeowners Association, Inc",
		"assoc_code" : "1892",
		"user_name" : "JOHN CHURCH",
		"user_email" : "colchurchjr@gmail.com"
	},
	{
		"association_name" : "Parkvue Village Homeowners Association Inc",
		"assoc_code" : "1986",
		"user_name" : "RUTH COATS",
		"user_email" : "ruth.coats88@gmail.com"
	},
	{
		"association_name" : "View At Brentwood Pointe, Inc.",
		"assoc_code" : "1750",
		"user_name" : "ALICIA R HAMILTON",
		"user_email" : "Alicia@mhclosings.com"
	},
	{
		"association_name" : "Townhomes Of Riverbridge Homeowners Association Inc",
		"assoc_code" : "1853",
		"user_name" : "AMBER DUVENTRE",
		"user_email" : "amberduventre@gmail.com"
	},
	{
		"association_name" : "Brookhaven Heights Townhomes Association, Inc.",
		"assoc_code" : "1399",
		"user_name" : "RORY O'DEA",
		"user_email" : "roryodea@gmail.com"
	},
	{
		"association_name" : "Crawford Creek Community Association, Inc.  1-31-2023",
		"assoc_code" : "1364",
		"user_name" : "Mark Ivey",
		"user_email" : "mark.ivey@iveygroup.com"
	},
	{
		"association_name" : "East Village Flats Condominium Inc",
		"assoc_code" : "1984",
		"user_name" : "JOEY ALLEN",
		"user_email" : "jballen62@yahoo.com"
	},
	{
		"association_name" : "Emerson At Crawford Creek Homeowners Association Inc  1-31-2023",
		"assoc_code" : "1982",
		"user_name" : "Mark Ivey",
		"user_email" : "mark.ivey@iveygroup.com"
	},
	{
		"association_name" : "Vinings Pointe Homeowners Association, Inc.",
		"assoc_code" : "1145",
		"user_name" : "Lawrence Joseph Blankenship",
		"user_email" : "jb@emailjb.com"
	},
	{
		"association_name" : "Fairhope Falls Owners Association Inc",
		"assoc_code" : "2255",
		"user_name" : "Cat Holladay",
		"user_email" : "poa@68ventures.com"
	},
	{
		"association_name" : "Fox Hollow Property Owners Association Inc   10-31-24",
		"assoc_code" : "2257",
		"user_name" : "Amanda Beyer",
		"user_email" : "Presidentfoxhollowhoa@gmail.com"
	},
	{
		"association_name" : "Summer Salt Owners Association Inc  4-30-24",
		"assoc_code" : "2297",
		"user_name" : "Andie Bills",
		"user_email" : "ALBills@drhorton.com"
	},
	{
		"association_name" : "Dorsey Woods Property Owners Association Inc",
		"assoc_code" : "2250",
		"user_name" : "Jackie Sheldon",
		"user_email" : "Jackiesheldon@earthlink.net"
	},
	{
		"association_name" : "Heather Terrace Property Owners Association Inc   1-31-25",
		"assoc_code" : "2261",
		"user_name" : "Gene Brieck",
		"user_email" : "Gene.heatherterrace@gmail.com"
	},
	{
		"association_name" : "Turnberry Crossing Owners Association Inc",
		"assoc_code" : "2300",
		"user_name" : "Brandon J. Thompson",
		"user_email" : "bravotango43@yahoo.com"
	},
	{
		"association_name" : "The Villages At Arbor Walk Homeowners Associaton Inc",
		"assoc_code" : "2301",
		"user_name" : "Cat Holladay",
		"user_email" : "cholladay@68ventures.com"
	},
	{
		"association_name" : "Old Norcross Regency Condominium Association Inc",
		"assoc_code" : "1375",
		"user_name" : "Kisung Lee",
		"user_email" : "kisung.kevin.lee@gmail.com"
	},
	{
		"association_name" : "Weatherstone Park Homeowners Association, Inc.  8-31-23",
		"assoc_code" : "947",
		"user_name" : "Grant Shaw",
		"user_email" : "gms_79@yahoo.com"
	},
	{
		"association_name" : "Carlton Condominium Association Inc",
		"assoc_code" : "2004",
		"user_name" : "DAVID HOLAN",
		"user_email" : "dholan@bellsouth.net"
	},
	{
		"association_name" : "Cascades Townhome Association Inc",
		"assoc_code" : "1839",
		"user_name" : "MAYA LINDSAY",
		"user_email" : "maya.dlindsay@gmail.com"
	},
	{
		"association_name" : "Hickory Hollow Condominium Association Inc",
		"assoc_code" : "1058",
		"user_name" : "Clara L Moore",
		"user_email" : "clynnmooreaka@gmail.com"
	},
	{
		"association_name" : "Inman Mews Condominium Association",
		"assoc_code" : "775",
		"user_name" : "TALA AMIRFAZLI",
		"user_email" : "inman.mews@gmail.com"
	},
	{
		"association_name" : "Wesley Hall Homeowners Association, Inc",
		"assoc_code" : "680",
		"user_name" : "Olga I. Rivera",
		"user_email" : "orivera3@yahoo.com"
	},
	{
		"association_name" : "Glenwood Park Pool Community Association Inc",
		"assoc_code" : "1174",
		"user_name" : "Eli Cohen",
		"user_email" : "ecohen173@gmail.com"
	},
	{
		"association_name" : "Dupont Commons Homeowners Association, Inc.",
		"assoc_code" : "1443",
		"user_name" : "Scott Carlyle",
		"user_email" : "sccarlyle@gmail.com"
	},
	{
		"association_name" : "Glenwood Park Comm - Parking",
		"assoc_code" : "247",
		"user_name" : "doughowell",
		"user_email" : "doug@westfin.com"
	},
	{
		"association_name" : "Ponce Place Condominium Association, Inc.",
		"assoc_code" : "1751",
		"user_name" : "Brandon Folsom",
		"user_email" : "m.b.folsom@gmail.com"
	},
	{
		"association_name" : "Stonebridge At Newnan Crossing Homeowners Association, Inc.",
		"assoc_code" : "1510",
		"user_name" : "Tim Ross",
		"user_email" : "tiross@yahoo.com"
	},
	{
		"association_name" : "Stonebridge Owners Association, Inc.",
		"assoc_code" : "1553",
		"user_name" : "Tim Ross",
		"user_email" : "tiross@yahoo.com"
	},
	{
		"association_name" : "Stonecrest Estates Homeowners Association, Inc.",
		"assoc_code" : "318",
		"user_name" : "Adam Slutzky",
		"user_email" : "adam@srgrealty.com"
	},
	{
		"association_name" : "Grove Park Homeowners Association Inc",
		"assoc_code" : "2133",
		"user_name" : "SANDRA HODGES",
		"user_email" : "shodges299@gmail.com"
	},
	{
		"association_name" : "Highlands Grove Office Condominium Association Inc",
		"assoc_code" : "1574",
		"user_name" : "Altitude Enterprises LLC",
		"user_email" : "ajanicholsdds@gmail.com"
	},
	{
		"association_name" : "Crabapple Commons Townhome Association, Inc.",
		"assoc_code" : "334",
		"user_name" : "William C. Mongole",
		"user_email" : "larrymongole@msn.com"
	},
	{
		"association_name" : "Brierfield Homeowners Association Inc",
		"assoc_code" : "1273",
		"user_name" : "Stephen Gillam",
		"user_email" : "brierfieldboard@brierfield.org"
	},
	{
		"association_name" : "Greer Park Homeowners Association Inc  4-30-23",
		"assoc_code" : "2052",
		"user_name" : "WILLIAM MORRIS II",
		"user_email" : "morrisww2@gmail.com"
	},
	{
		"association_name" : "Sheridan Parc Condominium Association Inc. 12-31-2022",
		"assoc_code" : "717",
		"user_name" : "Kelly Jackson",
		"user_email" : "gqv8@cdc.gov"
	},
	{
		"association_name" : "Park Shore Homeowners Association, Inc.",
		"assoc_code" : "2077",
		"user_name" : "WALTER BROWN",
		"user_email" : "RTVRESEARCH@GMAIL.COM"
	},
	{
		"association_name" : "Blakeley Forest Homeowners Association Inc  9-30-23",
		"assoc_code" : "2234",
		"user_name" : "Ford Walker",
		"user_email" : "fordwalker842@gmail.com"
	},
	{
		"association_name" : "Canaan Place Property Owners Association Inc",
		"assoc_code" : "2249",
		"user_name" : "Monica McKenzie",
		"user_email" : "lcdaphne@aol.com"
	},
	{
		"association_name" : "Gayfer Court Condominium Owners Association Inc  10-31-23",
		"assoc_code" : "2259",
		"user_name" : "Jeff Zoghby",
		"user_email" : "jdzoghby@gmail.com"
	},
	{
		"association_name" : "Gayfer Court Condominium Owners Association Inc  10-31-23",
		"assoc_code" : "2259",
		"user_name" : "Jeff Zoghby",
		"user_email" : "zoghby1229@gmail.com"
	},
	{
		"association_name" : "Olde Church Street Condominium Owners Association Inc",
		"assoc_code" : "2273",
		"user_name" : "Calvin Foster",
		"user_email" : "calvinfoster228@gmail.com"
	},
	{
		"association_name" : "Osprey Ridge Condominium Owners Association Inc  2-28-2023",
		"assoc_code" : "2274",
		"user_name" : "Altug Basaran",
		"user_email" : "basaranaltug@gmail.com"
	},
	{
		"association_name" : "The Historic Malbis Property Owners Association Inc  4-30-23",
		"assoc_code" : "2262",
		"user_name" : "Kevin Spriggs",
		"user_email" : "dixie_dog@msn.com"
	},
	{
		"association_name" : "Rileywood Property Owners Association Inc  3-31-23",
		"assoc_code" : "2280",
		"user_name" : "Jackson Lepine",
		"user_email" : "jacknola@att.net"
	},
	{
		"association_name" : "Summer Oaks Property Owners Association Inc",
		"assoc_code" : "2296",
		"user_name" : "Michael Deutsch",
		"user_email" : "michaelesther1983@att.net"
	},
	{
		"association_name" : "Oldfield Condominium Association Inc",
		"assoc_code" : "1991",
		"user_name" : "GEORGE FARIS",
		"user_email" : "georgejohnfaris@gmail.com"
	},
	{
		"association_name" : "Triple Crown Homeowners Association Inc",
		"assoc_code" : "2013",
		"user_name" : "Brian Bailey",
		"user_email" : "bjbailey14@yahoo.com"
	},
	{
		"association_name" : "Liberty Lofts And Townhomes Association Inc  9-30-23",
		"assoc_code" : "1928",
		"user_name" : "CONNIE SUHR",
		"user_email" : "csuhr@mindspring.com"
	},
	{
		"association_name" : "Virginia Hall Condo Assn",
		"assoc_code" : "1816",
		"user_name" : "KATHERINE RAMIREZ",
		"user_email" : "katerramah@gmail.com"
	},
	{
		"association_name" : "Unison Townhomes Condominium Association, Inc  12-31-23",
		"assoc_code" : "453",
		"user_name" : "DAVID T. VERDI",
		"user_email" : "IWANTITALL0104@GMAIL.COM"
	},
	{
		"association_name" : "Vickery Falls Townhome Association Inc",
		"assoc_code" : "2148",
		"user_name" : "Jason Symons",
		"user_email" : "jsymons@coca-cola.com"
	},
	{
		"association_name" : "Coventry Property Owners Association, Inc.",
		"assoc_code" : "393",
		"user_name" : "Alison Crews",
		"user_email" : "crews8594@bellsouth.net"
	},
	{
		"association_name" : "Greenway Park Owners Association  5-31-24",
		"assoc_code" : "1903",
		"user_name" : "TROY BENSON BARTON",
		"user_email" : "tbbarton@bellsouth.net"
	},
	{
		"association_name" : "Cottages At Eastern Lake Owners Association, Inc",
		"assoc_code" : "1925",
		"user_name" : "Robert Springer",
		"user_email" : "rtspringerlaw@sbcgobal.net"
	},
	{
		"association_name" : "Woodland Chase HOA INC",
		"assoc_code" : "2034",
		"user_name" : "Boldrick Wisdom",
		"user_email" : "bowisdom2@aol.com"
	},
	{
		"association_name" : "Sharps Vinyard Homeowner Association Inc",
		"assoc_code" : "1878",
		"user_name" : "Bette Vines",
		"user_email" : "betteevans8383@gmail.com"
	},
	{
		"association_name" : "1015 Piedmont Condo Association",
		"assoc_code" : "1741",
		"user_name" : "DURRETT EVANS",
		"user_email" : "durrettevans@gmail.com"
	},
	{
		"association_name" : "Carlyle Woods Condominium Association Inc  4-30-23",
		"assoc_code" : "214",
		"user_name" : "Carl J. Wendel",
		"user_email" : "boniwendel@gmail.com"
	},
	{
		"association_name" : "Vintage Square Homeowners Association Inc",
		"assoc_code" : "1960",
		"user_name" : "KIMBERLY DIMSON",
		"user_email" : "kimdimson@gmail.com"
	},
	{
		"association_name" : "Cedar Grove Village Homeowners Association, Inc.",
		"assoc_code" : "1511",
		"user_name" : "LAFAYE S. WALLACE",
		"user_email" : "lafayew@gmail.com"
	},
	{
		"association_name" : "Village Walk And Camden Village Hoa",
		"assoc_code" : "1721",
		"user_name" : "Bill Shaw",
		"user_email" : "bill.a.shaw@gmail.com"
	},
	{
		"association_name" : "Meadow Wood Condominium Association Inc",
		"assoc_code" : "1067",
		"user_name" : "MARLIN HARGROVE",
		"user_email" : "marlinhargrove@gmail.com"
	},
	{
		"association_name" : "Annelise Park Community Association Inc  3-31-23",
		"assoc_code" : "1940",
		"user_name" : "STEPHEN O DAVIS",
		"user_email" : "apcacommunity@yahoo.com"
	},
	{
		"association_name" : "Villages At Lake Ridge Homeowners Association, Inc",
		"assoc_code" : "565",
		"user_name" : "Patricia Mccoy",
		"user_email" : "pebm13@yahoo.com"
	},
	{
		"association_name" : "Villages At Bridlewood Community Association, Inc.",
		"assoc_code" : "592",
		"user_name" : "Reginald Stewart",
		"user_email" : "reggiestewart1968@icloud.com"
	},
	{
		"association_name" : "Park Place South Homeowners Association, Inc    10-31-2024",
		"assoc_code" : "513",
		"user_name" : "Mannery Nolen",
		"user_email" : "MANNOLEN1@GMAIL.COM"
	},
	{
		"association_name" : "Park Place South Homeowners Association, Inc    10-31-2024",
		"assoc_code" : "513",
		"user_name" : "LAURA ENGLISH",
		"user_email" : "lengver1@gmail.com"
	},
	{
		"association_name" : "Olmsted Community Association Inc",
		"assoc_code" : "1564",
		"user_name" : "CLYDE L. BARNETT",
		"user_email" : "clbarnett65@gmail.com"
	},
	{
		"association_name" : "Gardens At Arbor Springs Homeowners Association Inc",
		"assoc_code" : "1939",
		"user_name" : "JAMES BEVERIDGE",
		"user_email" : "JMBEVERIDGE2121@GMAIL.COM"
	},
	{
		"association_name" : "Central Park Lofts Condominium Association Inc  1-31-25",
		"assoc_code" : "1872",
		"user_name" : "Blake Cole",
		"user_email" : "zoomedn62@gmail.com"
	},
	{
		"association_name" : "Park Place South Lofts Unit Owners Association Inc",
		"assoc_code" : "1331",
		"user_name" : "Jannis Shannon",
		"user_email" : "jshannon@investatlanta.com"
	},
	{
		"association_name" : "Village Of Dunwoody Homeowner Association",
		"assoc_code" : "864",
		"user_name" : "Richard Scott Redmon",
		"user_email" : "scottredmon70@gmail.com"
	},
	{
		"association_name" : "Eastside Walk Community Association, Inc.  12-31-22",
		"assoc_code" : "2123",
		"user_name" : "ROB NORDYKE",
		"user_email" : "rob.nordyke@gmail.com"
	},
	{
		"association_name" : "Brookwood Forest Unit Owners Association, Inc",
		"assoc_code" : "627",
		"user_name" : "Jonathan W Baird\/Wright",
		"user_email" : "baird186@bellsouth.net"
	},
	{
		"association_name" : "Walden Pond Coweta County Hoa Inc  4-30-23",
		"assoc_code" : "2081",
		"user_name" : "JEFFREY MILLER",
		"user_email" : "jmiller252@gmail.com"
	},
	{
		"association_name" : "Newnan Lakes Business Center, Inc.",
		"assoc_code" : "1144",
		"user_name" : "andyulsh",
		"user_email" : "aulsh@batsoncookdev.com"
	},
	{
		"association_name" : "Retreat On West Point Lake Assn Inc",
		"assoc_code" : "1805",
		"user_name" : "bwright",
		"user_email" : "bwright202@charter.net"
	},
	{
		"association_name" : "Piedmont Commons Condominium Association",
		"assoc_code" : "789",
		"user_name" : "GMA Properties LLC",
		"user_email" : "geoandrews@mindspring.com"
	},
	{
		"association_name" : "Augusta Court Condominium Association, Inc.  5-31-23",
		"assoc_code" : "2172",
		"user_name" : "TOM UTTICH",
		"user_email" : "tuttich@gmail.com"
	},
	{
		"association_name" : "Montego Manor, Inc.  3-31-23",
		"assoc_code" : "2189",
		"user_name" : "ROBERT A. KALIEBE TRUST",
		"user_email" : "bobkaliebe20@gmail.com"
	},
	{
		"association_name" : "The Oldetowne Condominium Of Naples, Inc.  9-30-23",
		"assoc_code" : "2190",
		"user_name" : "JIM MADSON",
		"user_email" : "jamesmadson56@gmail.com"
	},
	{
		"association_name" : "Sea Pines At Bay Forest Condominium Association, Inc.  8-31-23",
		"assoc_code" : "2196",
		"user_name" : "GEORGE DISALVO",
		"user_email" : "GEODI61@AOL.COM"
	},
	{
		"association_name" : "Steeplechase Of Naples Condominium Associations, Inc.  1-31-23",
		"assoc_code" : "2199",
		"user_name" : "Richard Elnes",
		"user_email" : "relnes@elnesmarketing.com"
	},
	{
		"association_name" : "Paces Battle Homeowners Association, Inc.",
		"assoc_code" : "585",
		"user_name" : "Ariel Hickman",
		"user_email" : "arielalisehickman@gmail.com"
	},
	{
		"association_name" : "Village Row Homeowner Association, Inc.",
		"assoc_code" : "333",
		"user_name" : "PAMELA L WILSON",
		"user_email" : "plebeywilson@gmail.com"
	},
	{
		"association_name" : "Summit At West Ridge Homeowners Association Inc",
		"assoc_code" : "1859",
		"user_name" : "Chris Whittaker",
		"user_email" : "chris.whittaker@centurycommunities.com"
	},
	{
		"association_name" : "Mason Flats Condominium Association",
		"assoc_code" : "2061",
		"user_name" : "Sarah Lee",
		"user_email" : "sarah@sarahleeliving.com"
	},
	{
		"association_name" : "Brownstone Square Condominium Association Inc",
		"assoc_code" : "2038",
		"user_name" : "LINDA WILLIAMS",
		"user_email" : "miliwill1@comcast.net"
	},
	{
		"association_name" : "Brownstone Square Condominium Association Inc",
		"assoc_code" : "2038",
		"user_name" : "GERALDINE KING",
		"user_email" : "glking10@gmail.com"
	},
	{
		"association_name" : "Nesbit Lakes Homeowners Association, Inc.",
		"assoc_code" : "884",
		"user_name" : "William Wisdom",
		"user_email" : "wis1982@bellsouth.net"
	},
	{
		"association_name" : "Crabapple Crossing Owners Association Inc",
		"assoc_code" : "2223",
		"user_name" : "GARY WOOD",
		"user_email" : "garywood924@gmail.com"
	},
	{
		"association_name" : "Haynes Manor Property Owners Association, Inc.",
		"assoc_code" : "850",
		"user_name" : "Richard Kinton",
		"user_email" : "rkinton@icloud.com"
	},
	{
		"association_name" : "Villas At St Charles Property Owners Association Inc  5-31-24",
		"assoc_code" : "2304",
		"user_name" : "Dorothy Smoot",
		"user_email" : "dotsmoot2089@gmail.com"
	},
	{
		"association_name" : "Huntington Woods Homeowners Association Inc",
		"assoc_code" : "2266",
		"user_name" : "Dana Leblanc Martin",
		"user_email" : "Uamazeme11@gmail.com"
	},
	{
		"association_name" : "Rosewood Owners Association Inc",
		"assoc_code" : "2284",
		"user_name" : "Skkrenek@drhorton.com",
		"user_email" : "Skkrenek@drhorton.com"
	},
	{
		"association_name" : "Creekside At Vinings Homeowners Association Inc",
		"assoc_code" : "1573",
		"user_name" : "SARA PETROV",
		"user_email" : "president@creeksideatvinings.com"
	},
	{
		"association_name" : "Winfield Homeowners Association, Inc.   9-30-24",
		"assoc_code" : "1554",
		"user_name" : "JUSTIN LEWIS",
		"user_email" : "jtandie@gmail.com"
	},
	{
		"association_name" : "Kennesaw Battle Condominium Association Inc",
		"assoc_code" : "1640",
		"user_name" : "JUNE LITTLEPAGE",
		"user_email" : "jlittlepa@gmail.com"
	},
	{
		"association_name" : "Heritage Club Homeowners Association, Inc.",
		"assoc_code" : "1537",
		"user_name" : "Mary Johnson",
		"user_email" : "maryjgator@gmail.com"
	},
	{
		"association_name" : "Lakeshore Homeowners Association, Inc",
		"assoc_code" : "1600",
		"user_name" : "RICHARD KAPELA",
		"user_email" : "richard.kapela@gmail.com"
	},
	{
		"association_name" : "Wieuca Overlook Homeowners Association, Inc  12-31-23",
		"assoc_code" : "526",
		"user_name" : "Christoph J Fahrni",
		"user_email" : "Fahrni@gatech.edu"
	},
	{
		"association_name" : "Lenox Pointe Owners Association Inc  3-31-23",
		"assoc_code" : "1858",
		"user_name" : "KELLEY PROPERTY HOLDINGS, LLC",
		"user_email" : "kelley@hintatlanta.com"
	},
	{
		"association_name" : "North Ridge Condominium Association Inc",
		"assoc_code" : "1681",
		"user_name" : "MARKETEIA SMITH",
		"user_email" : "mymlgant@aol.com"
	},
	{
		"association_name" : "Avian Forest Homeowners Association Inc  5-31-23",
		"assoc_code" : "2031",
		"user_name" : "MONICA ROBINSON",
		"user_email" : "morobin@outlook.com"
	},
	{
		"association_name" : "Georgian Manor Condominium Association  5-31-24",
		"assoc_code" : "531",
		"user_name" : "AMANDA RENEE BABCOCK",
		"user_email" : "B_amanda1@outlook.com"
	},
	{
		"association_name" : "Hedges Park Homeowners Association Inc.  5-31-23",
		"assoc_code" : "1806",
		"user_name" : "INNOCENT CHIMA AMARA, JR.",
		"user_email" : "info@envivacor.com"
	},
	{
		"association_name" : "Country Hills Estates Homeowners Association Inc",
		"assoc_code" : "2124",
		"user_name" : "JEFF WEBER",
		"user_email" : "Jeff@garoofingandrepair.com"
	},
	{
		"association_name" : "Savoy At Town Brookhaven Townhome Association Inc",
		"assoc_code" : "1834",
		"user_name" : "JAMES WILDENBURG",
		"user_email" : "jameswildenburg@yahoo.com"
	},
	{
		"association_name" : "Park Regency Condominium Association Inc  12-31-22",
		"assoc_code" : "2136",
		"user_name" : "JALAL HAIDAR",
		"user_email" : "jhaidar@worldaviationforum.org"
	},
	{
		"association_name" : "Sterling Crossville Townhomes Unit Owners Association Inc",
		"assoc_code" : "1893",
		"user_name" : "LEE WILCOX",
		"user_email" : "leewilcox@icloud.com"
	},
	{
		"association_name" : "River Glen HOA (1), Inc.",
		"assoc_code" : "670",
		"user_name" : "STEPHEN DAVIS",
		"user_email" : "davis035@gmail.com"
	},
	{
		"association_name" : "Johnson Creek Homeowners Association, Inc.",
		"assoc_code" : "369",
		"user_name" : "John Martin",
		"user_email" : "jmartingtr@gmail.com"
	},
	{
		"association_name" : "Creekside At Kimball Bridge Homeowners Association",
		"assoc_code" : "1737",
		"user_name" : "Shaila Srinivasa",
		"user_email" : "shylusrini@gmail.com"
	},
	{
		"association_name" : "Crawford Oaks Homeowners Association, Inc",
		"assoc_code" : "1019",
		"user_name" : "Roger W. Roesler",
		"user_email" : "rogroe@aol.com"
	},
	{
		"association_name" : "Fowler Mill Community Association Inc",
		"assoc_code" : "1064",
		"user_name" : "Pavan Nanduri",
		"user_email" : "pk.nanduri@gmail.com"
	},
	{
		"association_name" : "Portland Row Community Association Inc  5-31-23",
		"assoc_code" : "2073",
		"user_name" : "T.W. CAUTHEN, III",
		"user_email" : "twcauthen@me.com"
	},
	{
		"association_name" : "Heritage Point Neighborhood Association Inc",
		"assoc_code" : "2108",
		"user_name" : "Lynn Forgue",
		"user_email" : "NO@NO.NO"
	},
	{
		"association_name" : "Jubilee Farms Owners Association Inc  2-29-24",
		"assoc_code" : "2267",
		"user_name" : "Steve Harbin",
		"user_email" : "steveharbin@forestar.com"
	},
	{
		"association_name" : "Waterford Subdivision Property Owners Association Inc",
		"assoc_code" : "2307",
		"user_name" : "Rick Faison",
		"user_email" : "rffish@bellsouth.net"
	},
	{
		"association_name" : "Silver Leaf Community Association Inc.",
		"assoc_code" : "1373",
		"user_name" : "SARA DAVIS",
		"user_email" : "sara.mj25@gmail.com"
	},
	{
		"association_name" : "Saddlebrook Community Association Inc.  10-31-23",
		"assoc_code" : "1329",
		"user_name" : "Judy Lawing",
		"user_email" : "justjudy619@gmail.com"
	},
	{
		"association_name" : "Retreat At Bay Creek Community Association Inc",
		"assoc_code" : "2024",
		"user_name" : "DONALD SMITH",
		"user_email" : "joannbsmith55@gmail.com"
	},
	{
		"association_name" : "Hamilton Preserve Homeowners Association Inc",
		"assoc_code" : "1973",
		"user_name" : "Kori Moore",
		"user_email" : "kinmoore@yahoo.com"
	},
	{
		"association_name" : "La Vista Condominum Association Inc",
		"assoc_code" : "1961",
		"user_name" : "BETH YOURA",
		"user_email" : "bethyoura@hotmail.com"
	},
	{
		"association_name" : "Brentwood Estates Homeowners Association Inc",
		"assoc_code" : "228",
		"user_name" : "SANFORD CULBERSON JR",
		"user_email" : "sanford.culberson@att.net"
	},
	{
		"association_name" : "Castle Pointe Hillside Commons Homeowners Association Inc  11-30-23",
		"assoc_code" : "1428",
		"user_name" : "BRETT MARQUIS",
		"user_email" : "BrettMarquis@bellsouth.net"
	},
	{
		"association_name" : "Stoneledge Community HOA Inc",
		"assoc_code" : "2316",
		"user_name" : "Stacy Sewell",
		"user_email" : "stacysewell.utec@gmail.com"
	},
	{
		"association_name" : "Preserve At Agricultural Village Assn",
		"assoc_code" : "1770",
		"user_name" : "Lindsay Young",
		"user_email" : "lbryant@loudermilkco.com"
	},
	{
		"association_name" : "Loch Highland Homeowners Association, Inc.",
		"assoc_code" : "2126",
		"user_name" : "Heidi Stephens",
		"user_email" : "lhha.heidistephens@gmail.com"
	},
	{
		"association_name" : "Lakeview Townhomes Condominium Association, Inc.   12-31-24",
		"assoc_code" : "1541",
		"user_name" : "BRANDON BELL",
		"user_email" : "jebbell1+hoa@gmail.com"
	},
	{
		"association_name" : "The Gardens Condominium Association, Inc.  3-31-23",
		"assoc_code" : "1436",
		"user_name" : "Lola Merritt",
		"user_email" : "lola_merritt@mednax.com"
	},
	{
		"association_name" : "James Creek Townhome Association, Inc  3-31-24",
		"assoc_code" : "1658",
		"user_name" : "CARMEN PATTERSON",
		"user_email" : "lcpattrsn@gmail.com"
	},
	{
		"association_name" : "Centennial Station Condominium Association Inc",
		"assoc_code" : "1514",
		"user_name" : "QUENTIN PEGRAM",
		"user_email" : "qpegram@gmail.com"
	},
	{
		"association_name" : "Ponce At Virginia Highlands Condominium Association, Inc.   12-31-24",
		"assoc_code" : "1621",
		"user_name" : "Wilson Sheldon",
		"user_email" : "wilson@wilsonsheldon.com"
	},
	{
		"association_name" : "A&P Lofts Condominium Assn",
		"assoc_code" : "1761",
		"user_name" : "CAREY S BLAKLEY",
		"user_email" : "c.stallings.blakley@gmail.com"
	},
	{
		"association_name" : "Heritage At Vinings Neighborhood Association, Inc.  10-31-23",
		"assoc_code" : "1646",
		"user_name" : "Suzanne White",
		"user_email" : "suzanne@suzannehwhite.com"
	},
	{
		"association_name" : "Cityview Lofts Condominium Association Inc",
		"assoc_code" : "1885",
		"user_name" : "MAISHA N. SHAW",
		"user_email" : "maishashaw@gmail.com"
	},
	{
		"association_name" : "Dunmore Residential Homeowners Association Inc",
		"assoc_code" : "2251",
		"user_name" : "Michael Taylor",
		"user_email" : "autogasguy10@outlook.com"
	},
	{
		"association_name" : "Firethorne Owners Association Inc  2-28-2023",
		"assoc_code" : "2256",
		"user_name" : "John Heinrich",
		"user_email" : "johnedwardheinrich@gmail.com"
	},
	{
		"association_name" : "Old Battles Village Property Owners Association",
		"assoc_code" : "2272",
		"user_name" : "Jason Pugh",
		"user_email" : "jasonpugh1025@gmail.com"
	},
	{
		"association_name" : "Summer Lake Property Owners Association Inc  9-30-23",
		"assoc_code" : "2295",
		"user_name" : "Thomas Dean",
		"user_email" : "DeanTS@yahoo.com"
	},
	{
		"association_name" : "Blackstone Lakes Owners Association Inc  4-30-23",
		"assoc_code" : "2233",
		"user_name" : "Kevin Cross",
		"user_email" : "kcross@gmx.com"
	},
	{
		"association_name" : "Bridlewood Farms Homeowners Association Inc  2-28-2023",
		"assoc_code" : "2237",
		"user_name" : "JM Felsman",
		"user_email" : "jmfelsman@gmail.com"
	},
	{
		"association_name" : "Magnolia Trace Owners Association Inc  2-28-2023",
		"assoc_code" : "2269",
		"user_name" : "Steve Segal",
		"user_email" : "stevesegalrealtor@gmail.com"
	},
	{
		"association_name" : "Tracery Owners Association Inc   1-31-25",
		"assoc_code" : "2299",
		"user_name" : "Philip Taffet",
		"user_email" : "ptaffet@msn.com"
	},
	{
		"association_name" : "3200 Clairmont North Condominium Association, Inc.",
		"assoc_code" : "1597",
		"user_name" : "Michael Moore",
		"user_email" : "mam37205@att.net"
	},
	{
		"association_name" : "Vickery Falls Lofts Condominium Association Inc",
		"assoc_code" : "2147",
		"user_name" : "BARRY ZIPP",
		"user_email" : "barryzipp@gmail.com"
	},
	{
		"association_name" : "Vickery Falls Owners Association Inc",
		"assoc_code" : "2149",
		"user_name" : "Jason Symons",
		"user_email" : "jsymons@coca-cola.com"
	},
	{
		"association_name" : "Lantern Walk Homeowners Association Inc.",
		"assoc_code" : "2090",
		"user_name" : "MARCUS PRINCE",
		"user_email" : "MARCUSF.PRINCE@ME.COM"
	},
	{
		"association_name" : "Northlake Commons Office Condo Assn",
		"assoc_code" : "1791",
		"user_name" : "BEN COHEN",
		"user_email" : "bjc@pricecolawgroup.com"
	},
	{
		"association_name" : "Bottle Works Condominium Association, Inc.",
		"assoc_code" : "1572",
		"user_name" : "Zakarah Morris",
		"user_email" : "Zrm85@yahoo.com"
	},
	{
		"association_name" : "Axis Condominium Association, Inc.",
		"assoc_code" : "1578",
		"user_name" : "Drew",
		"user_email" : "djackson@parkrealtyatlanta.com"
	},
	{
		"association_name" : "Axis Condominium Association, Inc.",
		"assoc_code" : "1578",
		"user_name" : "ANDREW JACKSON DAMECOURT",
		"user_email" : "djackson@parkrealtyatlanta.com"
	},
	{
		"association_name" : "La France Street Homeowners Association Inc  5-31-24",
		"assoc_code" : "1829",
		"user_name" : "Alexandra Ricca",
		"user_email" : "avricca@gmail.com"
	},
	{
		"association_name" : "Cityscapes Condominium Association, Inc.   12-31-24",
		"assoc_code" : "851",
		"user_name" : "Ted Ward",
		"user_email" : "theodore.w.ward@gmail.com"
	},
	{
		"association_name" : "Ridgecreek Condominium Association Inc  3-31-23",
		"assoc_code" : "2215",
		"user_name" : "Raj",
		"user_email" : "rajtowing@icloud.com"
	},
	{
		"association_name" : "Lanier Springs Homeowners Association Inc  2-29-24",
		"assoc_code" : "1005",
		"user_name" : "Joe Deegan",
		"user_email" : "jbd2525@gmail.com"
	},
	{
		"association_name" : "Heritage Point Property Owners Association, Inc",
		"assoc_code" : "1324",
		"user_name" : "JON STANLEY STANLEY",
		"user_email" : "rcr8803@aol.com"
	},
	{
		"association_name" : "The Magnolias Neighborhood Association Inc  1-31-2023",
		"assoc_code" : "1450",
		"user_name" : "HEIDI BOHLMAN",
		"user_email" : "hbohlmann23@gmail.com"
	},
	{
		"association_name" : "Regency At Mansell Townhome Association, Inc",
		"assoc_code" : "468",
		"user_name" : "Natalie",
		"user_email" : "nlsebastian@gmail.com"
	},
	{
		"association_name" : "Camden Ridge Homeowners Association, Inc.  12-31-2022",
		"assoc_code" : "1209",
		"user_name" : "Stephanie Hoops",
		"user_email" : "hoopss@bellsouth.net"
	},
	{
		"association_name" : "Stonebrooke Commons Homeowners Association, Inc.",
		"assoc_code" : "1777",
		"user_name" : "CAROL ULMER",
		"user_email" : "carol@stonebrookecommons.org"
	},
	{
		"association_name" : "Mansie Park Community Association Inc.  6-30-24",
		"assoc_code" : "2084",
		"user_name" : "Surendra Kanna",
		"user_email" : "kannasurendra@gmail.com"
	},
	{
		"association_name" : "Hollywood Villas Association, Inc.",
		"assoc_code" : "1700",
		"user_name" : "Chris Lipscomb",
		"user_email" : "chrislipscombhoa@gmail.com"
	},
	{
		"association_name" : "Mallard Creek Homeowners Association Inc",
		"assoc_code" : "2020",
		"user_name" : "STEPHEN FROST",
		"user_email" : "stephenlfrost@gmail.com"
	},
	{
		"association_name" : "Enclave At Oakdale Community Association Inc",
		"assoc_code" : "2089",
		"user_name" : "Angela  Ruffolo",
		"user_email" : "SOUTHERNSISTACOOKING@YAHOO.COM"
	},
	{
		"association_name" : "Collier Place Homeowners Association, Inc.  4-30-23",
		"assoc_code" : "719",
		"user_name" : "JAMES W JOHNSON JOHNSON",
		"user_email" : "Jjohnson5780@yahoo.com"
	},
	{
		"association_name" : "Village At Maplewood Condominium Association Inc   4-30-25",
		"assoc_code" : "2121",
		"user_name" : "Cathy Blackburn",
		"user_email" : "923cathyb@gmail.com"
	},
	{
		"association_name" : "Franklin Park Homeowners Association, Inc.",
		"assoc_code" : "1998",
		"user_name" : "INGER EBERHART",
		"user_email" : "inger.eberhart@gmail.com"
	},
	{
		"association_name" : "Vineyard At Yukon Homeowners Association Inc.",
		"assoc_code" : "2156",
		"user_name" : "Tholt",
		"user_email" : "tholt2007@gmail.com"
	},
	{
		"association_name" : "Jakes Landing Community Association Inc.",
		"assoc_code" : "2169",
		"user_name" : "Tholt",
		"user_email" : "tholt2007@gmail.com"
	},
	{
		"association_name" : "Landings At Kennesaw Mountain Homeowners Association Inc",
		"assoc_code" : "1628",
		"user_name" : "HOLLY MIDDLETON",
		"user_email" : "hollymiddleton81@gmail.com"
	},
	{
		"association_name" : "Centennial Commons Homeowners Association  12-31-23",
		"assoc_code" : "758",
		"user_name" : "Donald L. Roach",
		"user_email" : "cchoaprez@gmail.com"
	},
	{
		"association_name" : "High River Homeowners Association Inc",
		"assoc_code" : "1999",
		"user_name" : "Tholt",
		"user_email" : "tholt2007@gmail.com"
	},
	{
		"association_name" : "Ridenour Townpark Association Inc",
		"assoc_code" : "1496",
		"user_name" : "Ashley",
		"user_email" : "ashetuck@gmail.com"
	},
	{
		"association_name" : "Middleton Homeowners Assc, Inc.  7-31-23",
		"assoc_code" : "721",
		"user_name" : "Mhayes",
		"user_email" : "mhayes73@gmail.com"
	},
	{
		"association_name" : "Evian Condominium Association, Inc.  5-31-23",
		"assoc_code" : "930",
		"user_name" : "warren strickler",
		"user_email" : "warrenstrickler@comcast.net"
	},
	{
		"association_name" : "River Stone Homeowners Association Inc  12-31-2022",
		"assoc_code" : "1843",
		"user_name" : "ONDREI MCCULLOUGH",
		"user_email" : "omac1963@gmail.com"
	},
	{
		"association_name" : "The Deerings Condominium Association Inc",
		"assoc_code" : "1268",
		"user_name" : "SCOTT LANGE",
		"user_email" : "scottatlanta67@yahoo.com"
	},
	{
		"association_name" : "Hammocks Association Of Seagrove Beach",
		"assoc_code" : "1911",
		"user_name" : "OTALIP, LLC OTALIP, LLC",
		"user_email" : "VINCEPILATO@RWHCO.COM"
	},
	{
		"association_name" : "Seanest Village Homeowners Association Inc",
		"assoc_code" : "1918",
		"user_name" : "PATRICK BOWMAN",
		"user_email" : "pljbowman@gmail.com"
	},
	{
		"association_name" : "Crest Development Townhomes Owners Association, Inc.",
		"assoc_code" : "2113",
		"user_name" : "LEO TUCKER SPASSER",
		"user_email" : "LEOTUCKER@GMAIL.COM"
	},
	{
		"association_name" : "The Overlook Unit Owners Association Inc",
		"assoc_code" : "1010",
		"user_name" : "Carolyn Githieya",
		"user_email" : "cgithieya1@gmail.com"
	},
	{
		"association_name" : "Cottages At Lakeshore Tha",
		"assoc_code" : "1835",
		"user_name" : "SHERYL J MASSENBERG",
		"user_email" : "sgmassenberg@att.net"
	},
	{
		"association_name" : "Union Pointe Community Homeowners Association Inc",
		"assoc_code" : "1861",
		"user_name" : "PAULA D STAFFORD",
		"user_email" : "pjstafford22@yahoo.com"
	},
	{
		"association_name" : "Union Pointe Phase II Townhome Association Inc",
		"assoc_code" : "1941",
		"user_name" : "VANESSA A, LIRIANO",
		"user_email" : "valiriano@outlook.com"
	},
	{
		"association_name" : "Heartwood Owners Association, Inc.",
		"assoc_code" : "953",
		"user_name" : "Sonja Johansen",
		"user_email" : "skarapetian@hotmail.com"
	},
	{
		"association_name" : "St Charles Condominium Association",
		"assoc_code" : "1533",
		"user_name" : "NATHANIEL GOTTESMAN",
		"user_email" : "Nkgottesman@gmail.com"
	},
	{
		"association_name" : "Rivers Edge At Peachtree Creek Condo Assn, Inc",
		"assoc_code" : "998",
		"user_name" : "Mark Beasley",
		"user_email" : "mark.beasley@levelblue.com"
	},
	{
		"association_name" : "3400 Malone Condominium Association Inc",
		"assoc_code" : "1415",
		"user_name" : "Diane Estner",
		"user_email" : "destner0616@gmail.com"
	},
	{
		"association_name" : "Trent Village OA  4-30-25",
		"assoc_code" : "1460",
		"user_name" : "TRACY SCROGGINS",
		"user_email" : "tscroggins43@yahoo.com"
	},
	{
		"association_name" : "Hembree Creek Condominium Association, Inc.",
		"assoc_code" : "1538",
		"user_name" : "VICTORIA BOODOIAN",
		"user_email" : "vicaboo3@yahoo.com"
	},
	{
		"association_name" : "Governors Towne Club Homeowners Association, Inc.",
		"assoc_code" : "1534",
		"user_name" : "DANIEL NOLAN",
		"user_email" : "dgnolan3@gmail.com"
	},
	{
		"association_name" : "Highland Park Condominium Association, Inc.",
		"assoc_code" : "1699",
		"user_name" : "Lindsay Birchfield",
		"user_email" : "birchfield.lindsay@gmail.com"
	},
	{
		"association_name" : "Rosa Lee Court Condominium Association",
		"assoc_code" : "1711",
		"user_name" : "KAREN BROWN BROWN",
		"user_email" : "mkbrwn87@gmail.com"
	},
	{
		"association_name" : "Skyline-George Lofts Condominium Assn",
		"assoc_code" : "1714",
		"user_name" : "Lacy J Beasley",
		"user_email" : "lacy@retailstrategies.com"
	},
	{
		"association_name" : "Waterford Place Condominium Association, Inc.",
		"assoc_code" : "1796",
		"user_name" : "Jennifer E Ammons",
		"user_email" : "iamjammons@gmail.com"
	},
	{
		"association_name" : "Mercantile On Morris Condominium Association Inc",
		"assoc_code" : "2043",
		"user_name" : "Mack Cornwell",
		"user_email" : "mack@investwithnoble.com"
	},
	{
		"association_name" : "Polo Crossings Owners Association Inc",
		"assoc_code" : "2102",
		"user_name" : "JOHN MYERS",
		"user_email" : "jamyers09@gmail.com"
	},
	{
		"association_name" : "Windgate Homeowners Association Inc  3-31-25",
		"assoc_code" : "1875",
		"user_name" : "Kelly",
		"user_email" : "kelly_rabstejnek@yahoo.com"
	},
	{
		"association_name" : "Eagle Point Landing Homeowners Association, Inc  3-31-24",
		"assoc_code" : "411",
		"user_name" : "Keturah Pitman",
		"user_email" : "keturahaharris@gmail.com"
	},
	{
		"association_name" : "Eagle Point Landing Homeowners Association, Inc  3-31-24",
		"assoc_code" : "411",
		"user_name" : "KETURAH HARRIS PITTMAN",
		"user_email" : "keturahh@hotmail.com"
	},
	{
		"association_name" : "Glenridge Heights HOA",
		"assoc_code" : "1589",
		"user_name" : "Michael Gundy",
		"user_email" : "gundy5934@gmail.com"
	},
	{
		"association_name" : "Laguna Landing Owners Association Inc",
		"assoc_code" : "2014",
		"user_name" : "KIRSTEN KIRKPATRICK",
		"user_email" : "kbk9650@aol.com"
	},
	{
		"association_name" : "Highland Parks At Blue Mountain Beach Owners Association Inc  2-29-24",
		"assoc_code" : "1837",
		"user_name" : "RUSS ALDRICH",
		"user_email" : "russaldrich4694@gmail.com"
	},
	{
		"association_name" : "Moorings Townhome Owners Association Inc",
		"assoc_code" : "1846",
		"user_name" : "BARRY MARSHALL",
		"user_email" : "bmarshallnyc@gmail.com"
	},
	{
		"association_name" : "Canopies Owners Association Inc",
		"assoc_code" : "1946",
		"user_name" : "rusty",
		"user_email" : "Rustymhopper@gmail.com"
	},
	{
		"association_name" : "Magnolia Park Townhome Owners Association Inc",
		"assoc_code" : "1992",
		"user_name" : "KAREN EICHELBERGER",
		"user_email" : "karenauthement@yahoo.com"
	},
	{
		"association_name" : "North Lake Homeowners Associaton Inc  3-31-23",
		"assoc_code" : "2271",
		"user_name" : "Bill Withycombe",
		"user_email" : "james.withycombe@airbus.com"
	},
	{
		"association_name" : "Rock Creek Property Owners Association Inc  6-30-23",
		"assoc_code" : "2281",
		"user_name" : "Allan Beck",
		"user_email" : "allan.beck3@gmail.com"
	},
	{
		"association_name" : "Stillwater Property Owners Association Inc  2-29-24",
		"assoc_code" : "2291",
		"user_name" : "Jason Sikes",
		"user_email" : "sikes.jason@gmail.com"
	},
	{
		"association_name" : "Eastern Rock Creek Property Owners Association Inc",
		"assoc_code" : "2252",
		"user_name" : "Christopher Gates",
		"user_email" : "Chrisvg8s@att.net"
	},
	{
		"association_name" : "Eastern Shore Park Owners Association Inc",
		"assoc_code" : "2253",
		"user_name" : "Melissa Strain",
		"user_email" : "Melissa.Strain@samsclub.com"
	},
	{
		"association_name" : "Whitehouse Creek Plantation Property Owners Association Inc",
		"assoc_code" : "2312",
		"user_name" : "Elizabeth Long",
		"user_email" : "Elizabeth.Long@maac.com"
	},
	{
		"association_name" : "Highland Park At The Highlands Owners Association Inc  2-29-24",
		"assoc_code" : "2265",
		"user_name" : "John Troncone",
		"user_email" : "john.r.troncone@hotmail.com"
	},
	{
		"association_name" : "Wilkins Creek Estates Property Owners Association Inc  1-31-25",
		"assoc_code" : "2308",
		"user_name" : "Brad Reynolds",
		"user_email" : "reynowb@yahoo.com"
	},
	{
		"association_name" : "Hickory Valley II Condo Association, Inc.",
		"assoc_code" : "2153",
		"user_name" : "JANELL JUST",
		"user_email" : "janell.just@gmail.com"
	},
	{
		"association_name" : "Arlington Heights Homeowners Association",
		"assoc_code" : "1166",
		"user_name" : "James Rand",
		"user_email" : "linjim2207@gmail.com"
	},
	{
		"association_name" : "Wellington Buckhead Condominium Assn Inc",
		"assoc_code" : "1802",
		"user_name" : "MEGAN MENEELY",
		"user_email" : "mcmeneely@gmail.com"
	},
	{
		"association_name" : "Vickery Residential Association Inc",
		"assoc_code" : "1831",
		"user_name" : "THERESA SCHMIDT",
		"user_email" : "tajmr@msn.com"
	},
	{
		"association_name" : "Vickery Residential Association Inc",
		"assoc_code" : "1831",
		"user_name" : "Tad Braswell",
		"user_email" : "declarant@noemail.com"
	},
	{
		"association_name" : "St Charles North Condominium Homeowners Association Inc",
		"assoc_code" : "1243",
		"user_name" : "OLIVIA OOTEN",
		"user_email" : "OLIVIAOOTEN@GMAIL.COM"
	},
	{
		"association_name" : "Planterra Ridge Community Association, Inc.",
		"assoc_code" : "639",
		"user_name" : "ADAM STARRETT",
		"user_email" : "adam.starrett@gmail.com"
	},
	{
		"association_name" : "Three Thirty Condominium Association Ltd",
		"assoc_code" : "2209",
		"user_name" : "ZOYA MAHMOOD",
		"user_email" : "ayoz.mahmood@gmail.com"
	},
	{
		"association_name" : "700 Piedmont Condominium Association, Inc.",
		"assoc_code" : "1091",
		"user_name" : "Andrey L Shilnikov",
		"user_email" : "sveta4ka@yahoo.com"
	},
	{
		"association_name" : "Lakeview Neighborhood Association Inc",
		"assoc_code" : "1045",
		"user_name" : "Timothy Walker",
		"user_email" : "timothy.l.walker80@gmail.com"
	},
	{
		"association_name" : "Lakes Of White Oak Community Association, Inc",
		"assoc_code" : "1020",
		"user_name" : "SCOTT BOYD",
		"user_email" : "scottboyd125@outlook.com"
	},
	{
		"association_name" : "752 Moreland Avenue Condominium Association Inc.",
		"assoc_code" : "1841",
		"user_name" : "Jack Butler",
		"user_email" : "butler.jack@gmail.com"
	},
	{
		"association_name" : "Hedgerow Homeowners Association Inc",
		"assoc_code" : "1034",
		"user_name" : "Nick Collins",
		"user_email" : "n.collins2389@gmail.com"
	},
	{
		"association_name" : "Honours Townhouses Association, Inc.",
		"assoc_code" : "590",
		"user_name" : "AMY R. ODENEAL",
		"user_email" : "amyodeneal@gmail.com"
	},
	{
		"association_name" : "Sinclair Homeowners Association Inc  1-31-2023",
		"assoc_code" : "1995",
		"user_name" : "Mark Ivey",
		"user_email" : "mark.ivey@iveygroup.com"
	},
	{
		"association_name" : "City Federal Association, Inc.",
		"assoc_code" : "1693",
		"user_name" : "John Taylor",
		"user_email" : "tayl9629@bellsouth.net"
	},
	{
		"association_name" : "River Pointe Association, Inc.",
		"assoc_code" : "1709",
		"user_name" : "Farrell Stocksager",
		"user_email" : "farrellstockslager9875@gmail.com"
	},
	{
		"association_name" : "Seaboard Yard Townhomes Association, Inc.",
		"assoc_code" : "1713",
		"user_name" : "Dawson Smith",
		"user_email" : "wdawsonsmith@gmail.com"
	},
	{
		"association_name" : "Savannah Ridge Homeowner Association, Inc",
		"assoc_code" : "1972",
		"user_name" : "BENJAMIN SKELTON",
		"user_email" : "benskeltontroy@gmail.com"
	},
	{
		"association_name" : "Fieldstone Recreation Association",
		"assoc_code" : "1288",
		"user_name" : "Liz Bosker",
		"user_email" : "boskerfp@gmail.com"
	},
	{
		"association_name" : "Enclave At Fieldstone Homeowners Association Inc",
		"assoc_code" : "1289",
		"user_name" : "David B Orosz",
		"user_email" : "david@thefieldstonerec.com"
	},
	{
		"association_name" : "Glen At Fieldstone Homeowners Association Inc",
		"assoc_code" : "1290",
		"user_name" : "Maggie Ruenbanthoeng",
		"user_email" : "maggie@thefieldstonerec.com"
	},
	{
		"association_name" : "Fieldstone Court Homeowners Association Inc",
		"assoc_code" : "1291",
		"user_name" : "Carla Radzikinas",
		"user_email" : "carla.thecourthoa@gmail.com"
	},
	{
		"association_name" : "Fieldstone Court Homeowners Association Inc",
		"assoc_code" : "1291",
		"user_name" : "Ronald Romaniello",
		"user_email" : "ron.thecourthoa@gmail.com"
	},
	{
		"association_name" : "Park At Fieldstone Homeowners Association Inc",
		"assoc_code" : "1292",
		"user_name" : "Lee Willoughby",
		"user_email" : "gtdlee@yahoo.com"
	},
	{
		"association_name" : "Preserve At Fieldstone Property Owners Inc",
		"assoc_code" : "1293",
		"user_name" : "Liz Bosker",
		"user_email" : "boskerfp@gmail.com"
	},
	{
		"association_name" : "Villages At Sandtown Townhome Assn, Inc.",
		"assoc_code" : "475",
		"user_name" : "TALESHA TERRELL",
		"user_email" : "talesharene@gmail.com"
	},
	{
		"association_name" : "Brookmere Homeowners Association, Inc. 10-31-2022",
		"assoc_code" : "358",
		"user_name" : "Deborah Heilig",
		"user_email" : "designerd2@comcast.net"
	},
	{
		"association_name" : "Legacy At The River Line Neighborhood Association Inc",
		"assoc_code" : "1817",
		"user_name" : "LORI WHITE",
		"user_email" : "quinnlori@bellsouth.net"
	},
	{
		"association_name" : "Stoneybrook Homeowners Association Inc   6-11-24",
		"assoc_code" : "1612",
		"user_name" : "Lee Hansard",
		"user_email" : "leeroyliddell@aol.com"
	},
	{
		"association_name" : "Loftman Loft Condominium Association, Inc.",
		"assoc_code" : "374",
		"user_name" : "SUZI C RAYMOND",
		"user_email" : "suziray@gmail.com"
	},
	{
		"association_name" : "Landings At Calumet Condominium Association, Inc.",
		"assoc_code" : "1641",
		"user_name" : "Catherine Cleveland",
		"user_email" : "ccleveland6116@gmail.com"
	},
	{
		"association_name" : "Castleberry Square Condominium Association",
		"assoc_code" : "687",
		"user_name" : "Sean McPartlan",
		"user_email" : "seanmcp@yahoo.com"
	},
	{
		"association_name" : "Lehaven Condominium Association Inc",
		"assoc_code" : "1266",
		"user_name" : "AMBER EHRMAN-JONES",
		"user_email" : "johnandamberjones@yahoo.com"
	},
	{
		"association_name" : "Windhover Assn",
		"assoc_code" : "2222",
		"user_name" : "TYLER POWER",
		"user_email" : "powerfinancial818@gmail.com"
	},
	{
		"association_name" : "Tapestry at Le Jardin OA",
		"assoc_code" : "2320",
		"user_name" : "Kevin Spindel",
		"user_email" : "tapestrybdm8@gmail.com"
	},
	{
		"association_name" : "Oxmoor Ridge Residential Association, Inc.",
		"assoc_code" : "2323",
		"user_name" : "Brenda",
		"user_email" : "heylady731@yahoo.com"
	},
	{
		"association_name" : "Highland Plaza Association, Inc.",
		"assoc_code" : "2339",
		"user_name" : "Martin Woosley",
		"user_email" : "Martin.Woosley@highlandplaza.org"
	},
	{
		"association_name" : "Burnett Grant Park Condominium Association, Inc.",
		"assoc_code" : "2340",
		"user_name" : "Barkley Howard",
		"user_email" : "barkley.howard@outlook.com"
	},
	{
		"association_name" : "The Bohemian Homeowners Association, Inc.",
		"assoc_code" : "2334",
		"user_name" : "Alexandru Stelea",
		"user_email" : "alex.stelea@gmail.com"
	},
	{
		"association_name" : "Ivey Ridge Home Owners Association, Inc.",
		"assoc_code" : "2348",
		"user_name" : "Jason Miller",
		"user_email" : "jsnmlr@yahoo.com"
	},
	{
		"association_name" : "Airline Street Master Condominium Association, Inc.",
		"assoc_code" : "2326",
		"user_name" : "Abby Couick",
		"user_email" : "acouick@carterhaston.com"
	},
	{
		"association_name" : "Bristol Southside Association, Inc.",
		"assoc_code" : "2327",
		"user_name" : "Holly Parrish",
		"user_email" : "hmparri@gmail.com"
	},
	{
		"association_name" : "Princeton Place at Wiggins Bay Condominium Two Association, Inc.  4-30-24",
		"assoc_code" : "2357",
		"user_name" : "John Pogue",
		"user_email" : "johnpogue730@gmail.com"
	},
	{
		"association_name" : "Pirates' Bay Community Association, Inc.  10-31-24",
		"assoc_code" : "2353",
		"user_name" : "Stephen Ryan",
		"user_email" : "steve@risenandryan.com"
	},
	{
		"association_name" : "Birchwood Place Homeowners Association, Inc.",
		"assoc_code" : "2352",
		"user_name" : "Leif Helderman",
		"user_email" : "leifhelderman@gmail.com"
	},
	{
		"association_name" : "The Ridges of Blue Ridge Property Owners' Association, Inc.",
		"assoc_code" : "2361",
		"user_name" : "Tholt",
		"user_email" : "tholt2007@gmail.com"
	},
	{
		"association_name" : "Big Valley of Blue Ridge Property Owners' Association, Inc.",
		"assoc_code" : "2363",
		"user_name" : "Tholt",
		"user_email" : "tholt2007@gmail.com"
	},
	{
		"association_name" : "Canton Street Commons Homeowners Association, Inc.",
		"assoc_code" : "2359",
		"user_name" : "Amy Auriemma",
		"user_email" : "amylynn730@gmail.com"
	},
	{
		"association_name" : "Marbella Master Association, Inc.  12-31-23",
		"assoc_code" : "2411",
		"user_name" : "John Goolsby",
		"user_email" : "jmgoolsby@earthlink.net"
	},
	{
		"association_name" : "Paradise Retreat at Miramar Beach Homeowners Association, Inc.  5-31-23",
		"assoc_code" : "2413",
		"user_name" : "JB Beautrow",
		"user_email" : "jb@blastathletics.com"
	},
	{
		"association_name" : "Peacock's Point Replat Homeowner's Association, Inc.",
		"assoc_code" : "2414",
		"user_name" : "Scott Harris",
		"user_email" : "scott@shfgphx.com"
	},
	{
		"association_name" : "Players Club on The Bay, Inc.",
		"assoc_code" : "2416",
		"user_name" : "Kristin Zemis",
		"user_email" : "kristinzemis@gmail.com"
	},
	{
		"association_name" : "Beach Pointe Owners Association, Inc.",
		"assoc_code" : "2380",
		"user_name" : "Philip Michael Giammaresi",
		"user_email" : "m6resi@yahoo.com"
	},
	{
		"association_name" : "Breakers East Owners Association, Inc.  10-31-23",
		"assoc_code" : "2383",
		"user_name" : "Wayne S. Johnson",
		"user_email" : "waynesj17@gmail.com"
	},
	{
		"association_name" : "Breakers East Owners Association, Inc.  10-31-23",
		"assoc_code" : "2383",
		"user_name" : "Linda Kohut-Crosnier",
		"user_email" : "lindacrosnier@icloud.com"
	},
	{
		"association_name" : "Seashells By The Sea Master Association, Inc.",
		"assoc_code" : "2421",
		"user_name" : "Hayley Davis",
		"user_email" : "hayleydavis107@gmail.com"
	},
	{
		"association_name" : "Seascape, Phase Two, Association, Inc.   8-31-24",
		"assoc_code" : "2423",
		"user_name" : "Ed",
		"user_email" : "edrury85@icloud.com"
	},
	{
		"association_name" : "Seascape, Phase Two, Association, Inc.   8-31-24",
		"assoc_code" : "2423",
		"user_name" : "Ed Drury",
		"user_email" : "edrury85@icloud.com"
	},
	{
		"association_name" : "Crystal Dunes Owners' Association, Inc.  9-30-23",
		"assoc_code" : "2392",
		"user_name" : "William Collett",
		"user_email" : "billcollett16@gmail.com"
	},
	{
		"association_name" : "Gulfplace Retreat Owners Association, Inc.",
		"assoc_code" : "2400",
		"user_name" : "Christopher Gallagher",
		"user_email" : "kidzhouse@aol.com"
	},
	{
		"association_name" : "Kokomo Kove Owners Association, Inc.  12-31-23",
		"assoc_code" : "2404",
		"user_name" : "James Martin",
		"user_email" : "jam5173@gmail.com"
	},
	{
		"association_name" : "The Flats at Rosemary Beach Condominium Association, Inc.",
		"assoc_code" : "2428",
		"user_name" : "Dolf Roell",
		"user_email" : "dolfroell@gmail.com"
	},
	{
		"association_name" : "Magnolia Bay at Sandestin Homeowners Association, Inc.  2-29-24",
		"assoc_code" : "2407",
		"user_name" : "Gregg Pierce",
		"user_email" : "gpierce12@comcast.net"
	},
	{
		"association_name" : "Maravilla Condominium Association, Inc.",
		"assoc_code" : "2408",
		"user_name" : "Inc BCS Rentals",
		"user_email" : "esappenfield@att.net"
	},
	{
		"association_name" : "The Oaks at Niceville Condominium Association, Inc.",
		"assoc_code" : "2429",
		"user_name" : "Debbie Martin",
		"user_email" : "gloryflower@gmail.com"
	},
	{
		"association_name" : "Shipwatch Phase 1 Homeowners Association, Inc.",
		"assoc_code" : "2438",
		"user_name" : "Lisa Weber",
		"user_email" : "lisa.weber@comcast.net"
	},
	{
		"association_name" : "Walton Plantation Master Association, Inc. - 12-31-23",
		"assoc_code" : "2437",
		"user_name" : "Nancy Murphy",
		"user_email" : "nancy@murphyshomeservices.com"
	},
	{
		"association_name" : "Shoreline Garden Townhomes Owners' Association, Inc.",
		"assoc_code" : "2425",
		"user_name" : "Melissa McIntyre",
		"user_email" : "oconnmx@gmail.com"
	},
	{
		"association_name" : "Courtyards of Vinings Owners Association, Inc.",
		"assoc_code" : "2372",
		"user_name" : "Ted Hooper",
		"user_email" : "tedhooper78@gmail.com"
	},
	{
		"association_name" : "Beacon Lakes Property Owners Association, Inc.   1-31-25",
		"assoc_code" : "2368",
		"user_name" : "Jason Tenenbaum",
		"user_email" : "jtenenbaum@prologis.com"
	},
	{
		"association_name" : "Beacon Industrial Park Association, Inc.   1-31-25",
		"assoc_code" : "2439",
		"user_name" : "Jason Tenenbaum",
		"user_email" : "jtenenbaum@prologis.com"
	},
	{
		"association_name" : "ABC Property Owners' Association, Inc.   1-31-25",
		"assoc_code" : "2373",
		"user_name" : "Jason Tenenbaum",
		"user_email" : "jtenenbaum@prologis.com"
	},
	{
		"association_name" : "Park Central Owners' Association, Inc.   1-31-25",
		"assoc_code" : "2375",
		"user_name" : "Misty Polanco",
		"user_email" : "mpolanco@prologis.com"
	},
	{
		"association_name" : "Beacon at 97th Avenue Association, Inc.  1-31-25",
		"assoc_code" : "2370",
		"user_name" : "Jason Tenenbaum",
		"user_email" : "jtenenbaum@prologis.com"
	},
	{
		"association_name" : "Tuscan Ridge Homeowners Association, Inc.  12-31-23",
		"assoc_code" : "2443",
		"user_name" : "Carolyn Richardson",
		"user_email" : "lincolnr5159@gmail.com"
	},
	{
		"association_name" : "Garnier's Cay Phase II Owners Association, Inc.",
		"assoc_code" : "2442",
		"user_name" : "Andy Corbin",
		"user_email" : "ajc@tslinc.com"
	},
	{
		"association_name" : "Beacon Centre Master Association, Inc.   1-31-25",
		"assoc_code" : "2440",
		"user_name" : "Jason Tenenbaum",
		"user_email" : "jtenenbaum@prologis.com"
	},
	{
		"association_name" : "The Lodges at Steelwood Condominium Association, Inc.  10-31-2024",
		"assoc_code" : "2374",
		"user_name" : "Jon Keith",
		"user_email" : "krandle2@gmail.com"
	},
	{
		"association_name" : "Ivy Walk at Vinings Commercial Condominium Association, Inc.",
		"assoc_code" : "2458",
		"user_name" : "Justina McClellan",
		"user_email" : "jmcclellan@southcoastcenters.com"
	},
	{
		"association_name" : "Ivy Walk at Vinings Commercial Condominium Association, Inc.",
		"assoc_code" : "2458",
		"user_name" : "Amie Phillips",
		"user_email" : "amintz@southcoastcenters.com"
	},
	{
		"association_name" : "Roberts Cove Homeowners Association, Inc.  8-31-23",
		"assoc_code" : "2459",
		"user_name" : "Rebecca DiChiara",
		"user_email" : "RebeccaDiChiara@forestar.com"
	},
	{
		"association_name" : "Cahaba Commons Condominium Association, Inc.",
		"assoc_code" : "2460",
		"user_name" : "Novare Group",
		"user_email" : "srand@novaregroup.com"
	},
	{
		"association_name" : "Enclave at Wiley Bridge Homeowners Association, Inc.",
		"assoc_code" : "2462",
		"user_name" : "John Townsend",
		"user_email" : "john.townsend@siemens.com"
	},
	{
		"association_name" : "Glen At Level Creek Homeowners Association, Inc.",
		"assoc_code" : "2455",
		"user_name" : "Ken Johnson",
		"user_email" : "blessed111@icloud.com"
	},
	{
		"association_name" : "Promenade Ridge Homeowners Association, Inc.",
		"assoc_code" : "2463",
		"user_name" : "James Nash",
		"user_email" : "jnash@heatherlandhomes.com"
	},
	{
		"association_name" : "SouthPark Owners Association, Inc.",
		"assoc_code" : "2466",
		"user_name" : "Amanda Parsons",
		"user_email" : "aparsons@prologis.com"
	},
	{
		"association_name" : "Homeport Homeowners' Association, Inc.",
		"assoc_code" : "2473",
		"user_name" : "Jason Higgs",
		"user_email" : "afplt@yahoo.com"
	},
	{
		"association_name" : "Wedgewood Community Recreation Association, Inc.",
		"assoc_code" : "2482",
		"user_name" : "Bill Sweet",
		"user_email" : "deathbydaylight2020@gmail.com"
	},
	{
		"association_name" : "Arlo Modern Townhome Association, Inc.",
		"assoc_code" : "2484",
		"user_name" : "Aviel Biton AAI",
		"user_email" : "aviel.biton@aaidevelopment.com"
	},
	{
		"association_name" : "Highlands at Flat Shoals Community Association, Inc.",
		"assoc_code" : "2490",
		"user_name" : "Dennis Harold",
		"user_email" : "dharold@growthbyncrc.com"
	},
	{
		"association_name" : "Valor Ridge Owners Association, Inc.",
		"assoc_code" : "2486",
		"user_name" : "Carolyn D Anastasio",
		"user_email" : "CDAnastasio@DRHorton.com"
	},
	{
		"association_name" : "Park 85 at Braselton Owners' Association, Inc.    5-31-25",
		"assoc_code" : "2492",
		"user_name" : "Danita Coleman",
		"user_email" : "DMAYWEAT@prologis.com"
	},
	{
		"association_name" : "Braselton Business Park Owners' Association, Inc.  5-31-25",
		"assoc_code" : "2493",
		"user_name" : "Danita Coleman",
		"user_email" : "DMAYWEAT@prologis.com"
	},
	{
		"association_name" : "Lake Cyrus Master Owners' Association, Inc.",
		"assoc_code" : "2487",
		"user_name" : "Brian Pierson",
		"user_email" : "president@lakecyrus.com"
	},
	{
		"association_name" : "Friendship Business Park Proper Owner Association, Inc.  5-31-25",
		"assoc_code" : "2495",
		"user_name" : "Kathryn",
		"user_email" : "kguerreso@prologis.com"
	},
	{
		"association_name" : "The Boulevard Neighborhood Association, Inc.",
		"assoc_code" : "2485",
		"user_name" : "Paul Hagen",
		"user_email" : "phagen@adroitsurgical.com"
	},
	{
		"association_name" : "The Owners Association Of Hawk’s Landing, Inc.",
		"assoc_code" : "2498",
		"user_name" : "Alex Leveto",
		"user_email" : "alex.leveto@realtycompanies.us"
	},
	{
		"association_name" : "Lake Cyrus-6th Sector Residential Association, Inc.",
		"assoc_code" : "2505",
		"user_name" : "Shakuntla Parmer",
		"user_email" : "parmaral@hotmail.com"
	},
	{
		"association_name" : "Laurel Brooke Master Association, Inc.",
		"assoc_code" : "2503",
		"user_name" : "Robert D Feller",
		"user_email" : "feller@chariotsforhope.org"
	},
	{
		"association_name" : "The Retreat Neighborhood Association, Inc.",
		"assoc_code" : "2513",
		"user_name" : "Ronnie Hill",
		"user_email" : "rwhbhm@gmail.com"
	},
	{
		"association_name" : "Floyd Station Homeowners Association, Inc.",
		"assoc_code" : "2514",
		"user_name" : "Chris Pate",
		"user_email" : "chrispate15@gmail.com"
	},
	{
		"association_name" : "The Haven Neighborhood Association, Inc.",
		"assoc_code" : "2502",
		"user_name" : "wiley russell",
		"user_email" : "wileyrussell42@gmail.com"
	},
	{
		"association_name" : "Laurel Springs Association, Inc.",
		"assoc_code" : "2512",
		"user_name" : "Ronald McNeil",
		"user_email" : "rmmcneil@gmail.com"
	},
	{
		"association_name" : "Town Square on Glenn Abby Master Association, Inc.",
		"assoc_code" : "2515",
		"user_name" : "Jeff Kronengold",
		"user_email" : "jkronengold@tdondevelopment.com"
	},
	{
		"association_name" : "The Heritage at Grayson Homeowners Association, Inc.",
		"assoc_code" : "2522",
		"user_name" : "Stacee Brown",
		"user_email" : "info@staceebrown.com"
	},
	{
		"association_name" : "Yorkshire Condominium Association, Inc.",
		"assoc_code" : "2509",
		"user_name" : "Charles Kaften",
		"user_email" : "ckaften@yahoo.com"
	},
	{
		"association_name" : "Coopers Landing Homeowners Association, Inc.",
		"assoc_code" : "2525",
		"user_name" : "Dubner Saintilus",
		"user_email" : "dubner2001@yahoo.com"
	},
	{
		"association_name" : "Houston Springs Community Association, Inc.",
		"assoc_code" : "2529",
		"user_name" : "Neill O'Brien",
		"user_email" : "nobrien@houstonsprings.com"
	},
	{
		"association_name" : "Hunt Club Homeowners Association, Inc.",
		"assoc_code" : "2528",
		"user_name" : "Mike Dunn",
		"user_email" : "mjdunn419@gmail.com"
	},
	{
		"association_name" : "Summer Breeze Owners Association, Inc.",
		"assoc_code" : "2532",
		"user_name" : "Karen & Bob Suomela",
		"user_email" : "ksuomela@comcast.net"
	},
	{
		"association_name" : "330 McGill Place Condominium Association, Inc.",
		"assoc_code" : "2521",
		"user_name" : "John",
		"user_email" : "johnsonmobile@gmail.com"
	},
	{
		"association_name" : "Glenbrooke Homeowners Association, Inc.",
		"assoc_code" : "2543",
		"user_name" : "Jeff Cooper",
		"user_email" : "Coop802@comcast.net"
	},
	{
		"association_name" : "Settler's Lake Homeowners' Association, Inc.",
		"assoc_code" : "2542",
		"user_name" : "Mickey Norris",
		"user_email" : "mickeyhoa@hotmail.com"
	},
	{
		"association_name" : "Whispering Wind Homeowners' Association, Inc.",
		"assoc_code" : "2535",
		"user_name" : "Jillian Ford",
		"user_email" : "jford@chpbuilds.org"
	},
	{
		"association_name" : "Aberdeen Place Homeowners Association, Inc.",
		"assoc_code" : "2553",
		"user_name" : "Bob Simmons",
		"user_email" : "bobsimmonsatl@gmail.com"
	},
	{
		"association_name" : "Brookhaven at Sugarloaf Condominium Association, Inc.",
		"assoc_code" : "2552",
		"user_name" : "Jim Cantrell",
		"user_email" : "pfjim@bellsouth.net"
	},
	{
		"association_name" : "Miller's Pointe Homeowners Association, Inc.",
		"assoc_code" : "2549",
		"user_name" : "Lee Estock",
		"user_email" : "lee.estock@lennar.com"
	},
	{
		"association_name" : "Woodland Point Townhouse Corporation",
		"assoc_code" : "2561",
		"user_name" : "Betty Lynn Duley",
		"user_email" : "bettylynnduley@comcast.net"
	},
	{
		"association_name" : "Woodland Point Townhouse Corporation",
		"assoc_code" : "2561",
		"user_name" : "Genevieve Waelchli",
		"user_email" : "genevieve_ann@icloud.com"
	},
	{
		"association_name" : "Greenbrier Homeowners Association, Inc.",
		"assoc_code" : "2564",
		"user_name" : "Lisa.Strickland@lennar.com",
		"user_email" : "Lisa.strickland@Lennar.com"
	},
	{
		"association_name" : "Abberley Towneship Homeowners Association, Inc.",
		"assoc_code" : "2560",
		"user_name" : "Beatriz Aziz",
		"user_email" : "bp_3470@hotmail.com"
	},
	{
		"association_name" : "Duo Condominium Association, Inc.",
		"assoc_code" : "2562",
		"user_name" : "Levar Parkinson",
		"user_email" : "duopresident@gmail.com"
	},
	{
		"association_name" : "Brookhaven Manor Homeowners Association, Inc.  7-31-25",
		"assoc_code" : "2568",
		"user_name" : "Alexander Khusnutdinov",
		"user_email" : "al.khusnutdinov@gmail.com"
	},
	{
		"association_name" : "Planters Homeowners Association, Inc.",
		"assoc_code" : "2574",
		"user_name" : "Clay Gentry",
		"user_email" : "clayc.gentry@gmail.com"
	},
	{
		"association_name" : "The Property Owners Association of Snowden Place, Inc.",
		"assoc_code" : "2581",
		"user_name" : "Mike Daniiels",
		"user_email" : "danielsmcd@gmail.com"
	},
	{
		"association_name" : "Heathermoor Homeowners Association, Inc.",
		"assoc_code" : "2577",
		"user_name" : "Michael Hogenmiller",
		"user_email" : "hogenmillermike@gmail.com"
	},
	{
		"association_name" : "Donamere Community Association, Inc.",
		"assoc_code" : "2579",
		"user_name" : "Lynda Nicolay",
		"user_email" : "LYNDANICOLAY@GMAIL.COM"
	},
	{
		"association_name" : "Residences at Northwinds Summit Condominium Association, Inc.",
		"assoc_code" : "2539",
		"user_name" : "Briana Garcia",
		"user_email" : "NO@NO.NO"
	},
	{
		"association_name" : "Fernhurst Townhome Association, Inc.",
		"assoc_code" : "2588",
		"user_name" : "Lee Estock",
		"user_email" : "lee.estock@lennar.com"
	},
	{
		"association_name" : "Quail Landing Homeowners' Association, Inc.  2-28-25",
		"assoc_code" : "2591",
		"user_name" : "Teri Valvo",
		"user_email" : "Teari_69@yahoo.com"
	},
	{
		"association_name" : "Asbury Oak Townhome Association, Inc.",
		"assoc_code" : "2598",
		"user_name" : "Lee Estock",
		"user_email" : "lee.estock@lennar.com"
	},
	{
		"association_name" : "Stonehaven Homeowners Association, Inc.  4-30-25",
		"assoc_code" : "2593",
		"user_name" : "Michelle E. Johnson",
		"user_email" : "michelle.johnson@eonhealth.com"
	},
	{
		"association_name" : "Lost Garden Villas Owners Association, Inc.",
		"assoc_code" : "2586",
		"user_name" : "Carolyn D Anastasio",
		"user_email" : "CDAnastasio@DRHorton.com"
	},
	{
		"association_name" : "Pelican Landing Townhomes Owners Association, Inc.",
		"assoc_code" : "2585",
		"user_name" : "Carolyn D Anastasio",
		"user_email" : "CDAnastasio@DRHorton.com"
	},
	{
		"association_name" : "Westchester Place Homeowners Association, Inc.  1-31-25",
		"assoc_code" : "2599",
		"user_name" : "Debra Body",
		"user_email" : "dbody8534@yahoo.com"
	},
	{
		"association_name" : "The Lofts at Third & Broad Residential Condominium Association, Inc.",
		"assoc_code" : "2602",
		"user_name" : "Nelly Luthi",
		"user_email" : "Nluthi10@comcast.net"
	},
	{
		"association_name" : "The Lofts at Third & Broad Master Condominium Association, Inc.",
		"assoc_code" : "2601",
		"user_name" : "Nelly Luthi",
		"user_email" : "nluthi@comcast.net"
	},
	{
		"association_name" : "Crane Landing Owners Association, Inc.",
		"assoc_code" : "2605",
		"user_name" : "Carolyn D Anastasio",
		"user_email" : "CDAnastasio@DRHorton.com"
	},
	{
		"association_name" : "Eastmore Owners Association, Inc.",
		"assoc_code" : "2604",
		"user_name" : "David Roper",
		"user_email" : "david.roper@eastmorega.com"
	},
	{
		"association_name" : "Three Points at Chosewood Community Association, Inc.",
		"assoc_code" : "2544",
		"user_name" : "Michael Barrett",
		"user_email" : "mbarrett@growth-homes.com"
	},
	{
		"association_name" : "Oakhill Townhomes Homeowners Association, Inc.",
		"assoc_code" : "2606",
		"user_name" : "Prash Singh",
		"user_email" : "prash.byeo@gmail.com"
	},
	{
		"association_name" : "28th at Brookwood Townhome Community Association, Inc.",
		"assoc_code" : "2607",
		"user_name" : "Marc Herzberger",
		"user_email" : "herzberm@gmail.com"
	},
	{
		"association_name" : "Towns at Creekside Homeowners Association, Inc.",
		"assoc_code" : "2613",
		"user_name" : "Lee Estock",
		"user_email" : "lee.estock@lennar.com"
	},
	{
		"association_name" : "Sea Mist Condominium Owners' Association, Inc.  4-30-25",
		"assoc_code" : "2600",
		"user_name" : "Robert Smolik",
		"user_email" : "apapabenz@icloud.com"
	},
	{
		"association_name" : "Rocky Ridge Homeowners Association, Inc.",
		"assoc_code" : "2608",
		"user_name" : "Tina Holt",
		"user_email" : "tholt2007@gmail.com"
	},
	{
		"association_name" : "Eagle's Ridge Property Owners' Association, Inc.",
		"assoc_code" : "2614",
		"user_name" : "Lisa.Strickland@lennar.com",
		"user_email" : "Lisa.strickland@Lennar.com"
	},
	{
		"association_name" : "Horizon's Edge Homeowners' Association, Inc.",
		"assoc_code" : "2615",
		"user_name" : "Lisa.Strickland@lennar.com",
		"user_email" : "Lisa.strickland@Lennar.com"
	},
	{
		"association_name" : "Abbey Brook II Homeowners Association, Inc.",
		"assoc_code" : "2559",
		"user_name" : "Sara Shirah",
		"user_email" : "sshirah@smithdouglas.com"
	},
	{
		"association_name" : "Founders Station Condominium Association, Inc.",
		"assoc_code" : "2618",
		"user_name" : "Steven Cottrell",
		"user_email" : "steven.cottrell37@gmail.com"
	},
	{
		"association_name" : "Sawnee Corners Condominium Association, Inc.",
		"assoc_code" : "2619",
		"user_name" : "Thurman Chambers",
		"user_email" : "chambersthurman@yahoo.com"
	},
	{
		"association_name" : "Parkbrook Homeowners Association, Inc.",
		"assoc_code" : "2622",
		"user_name" : "Hunter Bell",
		"user_email" : "hbell@adamshomes.com"
	},
	{
		"association_name" : "Kingsridge on Highland Condominium Association",
		"assoc_code" : "2621",
		"user_name" : "Cara Speegle",
		"user_email" : "speeglecara@gmail.com"
	},
	{
		"association_name" : "Links Golf Villas Condominium Owners Association, Inc.",
		"assoc_code" : "2625",
		"user_name" : "Mary Ann Pfueger (Mildred)",
		"user_email" : "mpflueger52@gmail.com"
	},
	{
		"association_name" : "Poplar Springs Community Association, Inc.",
		"assoc_code" : "2629",
		"user_name" : "Derek Rouse",
		"user_email" : "derek.poplarspringsheights@gmail.com"
	},
	{
		"association_name" : "New Bedford Recreation Association, Inc.",
		"assoc_code" : "2628",
		"user_name" : "Michael Foley",
		"user_email" : "mrfoley@bellsouth.net"
	},
	{
		"association_name" : "Hosch Reserve Homeowners Association Inc.",
		"assoc_code" : "2633",
		"user_name" : "Talal Mourad",
		"user_email" : "talal@cornerstonehomebuilders.com"
	},
	{
		"association_name" : "Cannon Gate Condominium Association, Inc.",
		"assoc_code" : "2632",
		"user_name" : "Simeon",
		"user_email" : "fessthegamer@gmail.com"
	},
	{
		"association_name" : "Creekside Community Association, Inc.",
		"assoc_code" : "2630",
		"user_name" : "Claude Hyppolite",
		"user_email" : "claude.hyppolite@icloud.com"
	},
	{
		"association_name" : "Pecan Grove Property Owners' Association, Inc.",
		"assoc_code" : "2636",
		"user_name" : "Lisa.Strickland@lennar.com",
		"user_email" : "Lisa.strickland@Lennar.com"
	},
	{
		"association_name" : "Grove at Bella Terra Homeowners' Association, Inc.",
		"assoc_code" : "2640",
		"user_name" : "Lisa.Strickland@lennar.com",
		"user_email" : "Lisa.strickland@Lennar.com"
	},
	{
		"association_name" : "Bayou Ridge Homeowners' Association, Inc.",
		"assoc_code" : "2642",
		"user_name" : "Lisa.Strickland@lennar.com",
		"user_email" : "Lisa.strickland@Lennar.com"
	},
	{
		"association_name" : "Sarah Farms Phase II Property Owners Association, Inc.",
		"assoc_code" : "2639",
		"user_name" : "Lisa.Strickland@lennar.com",
		"user_email" : "Lisa.strickland@Lennar.com"
	},
	{
		"association_name" : "Melrose Property Owners Association, Inc.",
		"assoc_code" : "2638",
		"user_name" : "mword",
		"user_email" : "mword13@gmail.com"
	},
	{
		"association_name" : "Pointe Park Homeowners Association, Inc.",
		"assoc_code" : "2637",
		"user_name" : "Bruce Rippen",
		"user_email" : "NO@NO.NO"
	},
	{
		"association_name" : "Soleil Belmont Park Community Association, Inc.",
		"assoc_code" : "2645",
		"user_name" : "john.gaskin@pmcommunities.com",
		"user_email" : "john.gaskin@pmcommunities.com"
	},
	{
		"association_name" : "Crown Park Homeowners Association, Inc.",
		"assoc_code" : "2644",
		"user_name" : "Darren Rosner",
		"user_email" : "darrenbrian@gmail.com"
	},
	{
		"association_name" : "Stables at Happy Valley Homeowners Association, Inc.",
		"assoc_code" : "2647",
		"user_name" : "Lee Estock",
		"user_email" : "lee.estock@lennar.com"
	},
	{
		"association_name" : "Windswept Estates Property Owners Association, Inc.",
		"assoc_code" : "2649",
		"user_name" : "Layne Mayerstein",
		"user_email" : "layne.mayerstein@gmail.com"
	},
	{
		"association_name" : "Wintercrest Condominium Association, Inc.",
		"assoc_code" : "2652",
		"user_name" : "Alicia Kirkland",
		"user_email" : "aliciadkirkland@gmail.com"
	},
	{
		"association_name" : "Summit View PUD Homeowners Asscociation, Inc.",
		"assoc_code" : "2650",
		"user_name" : "Lee Estock",
		"user_email" : "lee.estock@lennar.com"
	},
	{
		"association_name" : "Diamante Owners Association Inc.",
		"assoc_code" : "2643",
		"user_name" : "Robert Owen",
		"user_email" : "robbyowen94@gmail.com"
	}
    ]

    count = 0
    for record in data :
        property_obj = Property.objects.filter(property_code=record['assoc_code']).first()
        if property_obj :
            count += 1
            AssociationBoard.objects.create(association=property_obj, name=record['user_name'], email=record['user_email'])
    print(count)



def add_association_address() :
    data = [
	{
		"association_name" : "Presidential Valley",
		"assoc_code" : "999",
		"Address1" : "N Olympian Way SW",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30310"
	},
	{
		"association_name" : "Riversong Unit Owners Association, Inc.  2-29-24",
		"assoc_code" : "1584",
		"Address1" : "105 Riversong Dr",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Wyngate Townhome Association Inc",
		"assoc_code" : "1719",
		"Address1" : "201 Azalea Circle",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Falling Waters Residential Association, Inc.",
		"assoc_code" : "1759",
		"Address1" : "125 Mountainside Parkway #1",
		"City" : "Ellijay",
		"State" : "GA",
		"Zip" : "30563"
	},
	{
		"association_name" : "Provenance At Sandy Springs Townhome Association, Inc.",
		"assoc_code" : "1807",
		"Address1" : "6555 Roswell Road",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Canterbury Farms Homeowners Association Inc",
		"assoc_code" : "1616",
		"Address1" : "101 Rondak Circle",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "The Northshore At The Golf Club Of Georgia Hoa Inc  3-31-24",
		"assoc_code" : "877",
		"Address1" : "2120 Blackheath Trce",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "700 Moores Mill Road Nw Condominium Association Inc",
		"assoc_code" : "1822",
		"Address1" : "700 Moores Mill Rd NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Trammel Ridge Community Association, Inc",
		"assoc_code" : "1682",
		"Address1" : "2510 Castlerock Ct",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Post Oak Glen Homeowners Association Inc",
		"assoc_code" : "1980",
		"Address1" : "5610 Hammock Way",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30028"
	},
	{
		"association_name" : "Preserve At Etowah Homeowners Association, Inc",
		"assoc_code" : "420",
		"Address1" : "9010 Indian Overlook Trail",
		"City" : "Ball Ground",
		"State" : "GA",
		"Zip" : "30107"
	},
	{
		"association_name" : "Inman Hills Condominium Association, Inc",
		"assoc_code" : "461",
		"Address1" : "Alta Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Woodlands Homeowners Association Inc  2-29-24",
		"assoc_code" : "1886",
		"Address1" : "Woodlands Parkway",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Woodlands Court Homeowners Association Inc  2-29-24",
		"assoc_code" : "1929",
		"Address1" : "Woodlands Pkwy",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Woodland Views Townhome Association Inc  2-29-24",
		"assoc_code" : "1981",
		"Address1" : "Woodlands Parkway",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Fredonia Mountain Nature Resort Homeowners Association, Inc.  12-31-2022",
		"assoc_code" : "2140",
		"Address1" : None,
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : None
	},
	{
		"association_name" : "Lenox Creekside Condominium Association Inc - 09\/30\/22",
		"assoc_code" : "2143",
		"Address1" : None,
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : None
	},
	{
		"association_name" : "Kress Lofts Homeowners Association Inc",
		"assoc_code" : "1953",
		"Address1" : "5th Ave N,",
		"City" : "Nashville",
		"State" : "TN",
		"Zip" : "37219"
	},
	{
		"association_name" : "Churchill Property Owners Association Inc  12-31-23",
		"assoc_code" : "2244",
		"Address1" : "1161 Almeda Ct",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : "36527"
	},
	{
		"association_name" : "Rayne Plantation Property Owners Association Inc",
		"assoc_code" : "2279",
		"Address1" : "31995 Badger Ct",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : "36527"
	},
	{
		"association_name" : "Stonebridge Property Owners Association Inc",
		"assoc_code" : "2293",
		"Address1" : "13088 Monticello Blvd.",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : "36527"
	},
	{
		"association_name" : "Stonebridge II Owners Association Inc",
		"assoc_code" : "2294",
		"Address1" : "13088 Monticello Blvd.",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : "36527"
	},
	{
		"association_name" : "Churchill Downs Condominium Owners Association Inc   12-31-24",
		"assoc_code" : "2238",
		"Address1" : "33156-B Stables Dr",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : "36527"
	},
	{
		"association_name" : "The Circle At Steelwood Condominium Owners Association Inc  1-31-25",
		"assoc_code" : "2245",
		"Address1" : "32760 Steelwood Ridge Road",
		"City" : "Loxley",
		"State" : "AL",
		"Zip" : "36551"
	},
	{
		"association_name" : "Audubon Property Owners Association Inc",
		"assoc_code" : "2229",
		"Address1" : "Alder Ave",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : "36527"
	},
	{
		"association_name" : "Walden Subdivision Owners Association Inc  12-31-2022",
		"assoc_code" : "2305",
		"Address1" : None,
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Providence Neighborhood Association, Inc.",
		"assoc_code" : "2137",
		"Address1" : "Veterans Memorial Hwy SE",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "1898 Wycliff Condominium Association, Inc",
		"assoc_code" : "571",
		"Address1" : "1898 Wycliff Rd NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Brushworks Condominium Association, Inc.",
		"assoc_code" : "916",
		"Address1" : "HILLIARD ST SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Muirfield Village Condominium Association, Inc.",
		"assoc_code" : "995",
		"Address1" : "6103 Malloway Ct,",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Muirfield Property Owners Association, Inc.",
		"assoc_code" : "996",
		"Address1" : "6815 Marlow Dr.",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Bridgetowne Community Association Inc",
		"assoc_code" : "1669",
		"Address1" : "3925 Pointe Vecchio Cir.",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Tuxford Homeowners Association, Inc",
		"assoc_code" : "460",
		"Address1" : "750 Arkwith Way",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Peachtree Court Homeowners Association Inc",
		"assoc_code" : "233",
		"Address1" : "Diplomat Dr.",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Reserve At Celebration Village Condominium Association, Inc.",
		"assoc_code" : "1774",
		"Address1" : "3315 Celebration Dr.",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "McGinnis Reserve Community Association Inc",
		"assoc_code" : "1013",
		"Address1" : "700 Willow Glen Way",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Clarkstone Village Homeowners Association, Inc.",
		"assoc_code" : "1148",
		"Address1" : "4702 Clarkstone Dr.",
		"City" : "Flowery Branch",
		"State" : "GA",
		"Zip" : "30542"
	},
	{
		"association_name" : "Evergreen Community Association, Inc.  11-30-24",
		"assoc_code" : "759",
		"Address1" : "1122 Eastmill Cove",
		"City" : "Dacula",
		"State" : "GA",
		"Zip" : "30019"
	},
	{
		"association_name" : "Greenreef Owners Association, Inc.",
		"assoc_code" : "1819",
		"Address1" : "Scenic Hwy 98",
		"City" : "Destin",
		"State" : "FL",
		"Zip" : "32541"
	},
	{
		"association_name" : "Graydon Buckhead Condominium Association Inc  12-31-23",
		"assoc_code" : "2154",
		"Address1" : "Bolling Way NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Waterscape Condominium Owners Association Inc",
		"assoc_code" : "2139",
		"Address1" : "Santa Rosa Blvd",
		"City" : "Fort Walton Beach",
		"State" : "FL",
		"Zip" : "32548"
	},
	{
		"association_name" : "Gant Quarters Millbrook Farm Hoa",
		"assoc_code" : "1569",
		"Address1" : "32 Brookcrest Dr",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30068"
	},
	{
		"association_name" : "Crossville Commons Condominium Association., Inc.",
		"assoc_code" : "1643",
		"Address1" : "560 West Crossville Rd",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Mill Park Condo Assn  6-30-24",
		"assoc_code" : "1813",
		"Address1" : "Weavers White Lane",
		"City" : "Austell",
		"State" : "GA",
		"Zip" : "30106"
	},
	{
		"association_name" : "Walton Reserve Homeowners Association, Inc.",
		"assoc_code" : "1497",
		"Address1" : "2163 Groover Rd",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30062"
	},
	{
		"association_name" : "Cambridge Walk At Scufflegrit Homeowners Association, Inc.",
		"assoc_code" : "1468",
		"Address1" : "1599 Cambridge Pl",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "Town Village II Owners Association",
		"assoc_code" : "1665",
		"Address1" : "Hidden Forest Ct",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30044"
	},
	{
		"association_name" : "Silveroak Hoa",
		"assoc_code" : "1738",
		"Address1" : "5383 Hill Road",
		"City" : "Acworth",
		"State" : "GA",
		"Zip" : "30101"
	},
	{
		"association_name" : "Heights At Spring Road Condominium Association Inc",
		"assoc_code" : "1748",
		"Address1" : "Spring Rd SE,",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Mountain Brook Residential A Owners Assn",
		"assoc_code" : "1767",
		"Address1" : "14200 Highway 92",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Laurel Canyon Community Association Inc",
		"assoc_code" : "2011",
		"Address1" : "Laurel Canyon Trail",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "Estates At Brooke Park Homeowners Association Inc",
		"assoc_code" : "1599",
		"Address1" : "401 Mountain Point",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30115"
	},
	{
		"association_name" : "Charlton Forge Homeowners Association Inc",
		"assoc_code" : "1844",
		"Address1" : "973 Marbury Ct. SW",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30064-2990"
	},
	{
		"association_name" : "Willow Creek Swim And Tennis Association  12-31-24",
		"assoc_code" : "1411",
		"Address1" : "Jamerson Rd and Willow Creek Dr",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Fairmont Homeowners Association, Inc.",
		"assoc_code" : "1605",
		"Address1" : "3150 Keyingham Way",
		"City" : "ALPHARETTA",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Paden Cove Homeowners Association, Inc.",
		"assoc_code" : "961",
		"Address1" : "250 Paden Cove Trail",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30044"
	},
	{
		"association_name" : "Apple Pie Ridge Homeowners Association  12-31-23",
		"assoc_code" : "1674",
		"Address1" : "1048 Baldwin Heights Rd",
		"City" : "Baldwin",
		"State" : "GA",
		"Zip" : "30511"
	},
	{
		"association_name" : "Meranova Homeowners Association Inc",
		"assoc_code" : "1993",
		"Address1" : "2155 Well Springs Drive",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Ivy Creek Townhome Association Inc",
		"assoc_code" : "1007",
		"Address1" : "1899 Appaloosa Mill Circle",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Heritage Pointe Homeowners Association Inc",
		"assoc_code" : "1528",
		"Address1" : "Lilac Creek Trail",
		"City" : "Gainesville",
		"State" : "GA",
		"Zip" : "30507"
	},
	{
		"association_name" : "Riveredge Landing Homeowners Association, Inc.",
		"assoc_code" : "855",
		"Address1" : "694 River Bridge Drive",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30046"
	},
	{
		"association_name" : "Champions View Community Association, Inc.  5-31-23",
		"assoc_code" : "868",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Williamsburg Square Townhomes Homeowners Assoc  3-31-24",
		"assoc_code" : "1729",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Slaton Manor Condominium Association, Inc.",
		"assoc_code" : "1470",
		"Address1" : "PHARR COURT SOUTH",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Sandestin Harbour Point Condominium Association, Inc",
		"assoc_code" : "2019",
		"Address1" : "Harbour Point Lane",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550"
	},
	{
		"association_name" : "Daxton On The Bay Homeowners Association Inc.",
		"assoc_code" : "2046",
		"Address1" : "Bayou Edge Landing",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Liberty Oaks Homeowners Association Inc",
		"assoc_code" : "2047",
		"Address1" : "Paradise Palm Circle",
		"City" : "Crestview",
		"State" : "FL",
		"Zip" : "32536"
	},
	{
		"association_name" : "Plantation Condominium Association, Inc.  6-1-23",
		"assoc_code" : "1507",
		"Address1" : "100 Plantation Circle",
		"City" : "Clarkston",
		"State" : "GA",
		"Zip" : "30021"
	},
	{
		"association_name" : "Blue Stone Condominium Association Inc",
		"assoc_code" : "1965",
		"Address1" : "6105 Bluestone Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Fall Creek Homeowners Assocation Inc",
		"assoc_code" : "2057",
		"Address1" : "2165 Village Centre Drive",
		"City" : "Loganville",
		"State" : "GA",
		"Zip" : "30052"
	},
	{
		"association_name" : "Lenox Oaks Homeowners Association Inc",
		"assoc_code" : "1492",
		"Address1" : "855 Lenox Oaks Circle NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Ashworth Homeowners Association, Inc.",
		"assoc_code" : "730",
		"Address1" : "4977 Dunwoody Terrace Cove",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30338"
	},
	{
		"association_name" : "Arbors At Sugarloaf Condominium Association",
		"assoc_code" : "982",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Glenrose Homeowners Association Inc",
		"assoc_code" : "1263",
		"Address1" : "3369 Glenrose Drive",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30341"
	},
	{
		"association_name" : "Sierra West Condominium Association Inc",
		"assoc_code" : "1635",
		"Address1" : "1000 Summer Pl NW",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30071"
	},
	{
		"association_name" : "Governors Ridge Homeowners Association, Inc",
		"assoc_code" : "554",
		"Address1" : "2330 Mitchell Road",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30071"
	},
	{
		"association_name" : "Hammond Heights Condominium Association, Inc.",
		"assoc_code" : "828",
		"Address1" : "252 Le Gran Bend",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "St James Condominium Association, Inc.",
		"assoc_code" : "1473",
		"Address1" : "Lenox Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Lakeplace At Grayton Beach Owners Association, Inc 10-31-2022",
		"assoc_code" : "1913",
		"Address1" : None,
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Fairway Villas Owners Association Inc",
		"assoc_code" : "1932",
		"Address1" : "Masters Court",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Creek Park Owners Association Inc  12-31-23",
		"assoc_code" : "2032",
		"Address1" : "Patina Blvd",
		"City" : "Inlet Beach",
		"State" : "FL",
		"Zip" : "32461"
	},
	{
		"association_name" : "Escada Block A Homeowners Association Inc  3-31-24",
		"assoc_code" : "2141",
		"Address1" : "Calle Escada",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "The Walk At Legacy Condominium Association, Inc.  12-31-24",
		"assoc_code" : "1730",
		"Address1" : "6162 Holly Park Ln SE",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Century Lofts Condominium Association Inc  6-30-24",
		"assoc_code" : "264",
		"Address1" : "505 Whitehall St SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30303"
	},
	{
		"association_name" : "Cascade Professional Park Business Condominium  2-29-24",
		"assoc_code" : "498",
		"Address1" : "1180 Fairburn Rd SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "Wellesley Homeowners Association, Inc.",
		"assoc_code" : "806",
		"Address1" : "3341 Wickum Rd",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Westbrook Homeowners Association, Inc.",
		"assoc_code" : "889",
		"Address1" : "6701 Brookfield Way",
		"City" : "Douglasville",
		"State" : "GA",
		"Zip" : "30134"
	},
	{
		"association_name" : "Guilford Forest Homeowners Association Inc.",
		"assoc_code" : "2128",
		"Address1" : "4740 Guilford Forest Dr SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "Park Place South Community Association Inc",
		"assoc_code" : "274",
		"Address1" : "250 Amal Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30315"
	},
	{
		"association_name" : "Oakview Townhome Association",
		"assoc_code" : "1652",
		"Address1" : "1325 Oakview Road",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Dogwood Court, A Condominium, Inc.",
		"assoc_code" : "882",
		"Address1" : "3300 Dogwood Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30354"
	},
	{
		"association_name" : "Lakeside At Eagles Landing Homeowners Association Inc  11-30-2022",
		"assoc_code" : "1285",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Mountain Brook Park Owners Association, Inc.  12-31-2022",
		"assoc_code" : "1707",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Southlake Residential Association, Inc",
		"assoc_code" : "2005",
		"Address1" : "Southlake Parkway",
		"City" : "Hoover",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Southlake Business Association, Inc.",
		"assoc_code" : "2006",
		"Address1" : "Southlake Parkway",
		"City" : "Hoover",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Southlake Townhomes Owners Association Inc.",
		"assoc_code" : "2039",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Chase Plantation Third Sector Homeowners Association Inc",
		"assoc_code" : "1832",
		"Address1" : "Chase Plantation Circle",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Riverchase Residential Association, Inc.",
		"assoc_code" : "1765",
		"Address1" : "Club Rd",
		"City" : "Hoover",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Stratford Place Homeowners Association Inc 10-31-2022",
		"assoc_code" : "2079",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Woodland Village Condominium Association Inc",
		"assoc_code" : "2095",
		"Address1" : "Woodland Village Drive",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35216"
	},
	{
		"association_name" : "2500 Peachtree Condominium Association, Inc.",
		"assoc_code" : "447",
		"Address1" : "PEACHTREE RD NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Swift Creek Community Owners Association, Inc.  2-28-2023",
		"assoc_code" : "2018",
		"Address1" : None,
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Verandas At Freeport Owners Association",
		"assoc_code" : "2171",
		"Address1" : "Palm Shadow Wy",
		"City" : "Freeport",
		"State" : "FL",
		"Zip" : "32439"
	},
	{
		"association_name" : "Lagrange Landing Owners Association Inc   5-31-25",
		"assoc_code" : "1912",
		"Address1" : "South Marsh",
		"City" : "Freeport",
		"State" : "FL",
		"Zip" : "32439"
	},
	{
		"association_name" : "Magnolia Bay Estates Owners Association  9-30-24",
		"assoc_code" : "1914",
		"Address1" : "J Hunters Way",
		"City" : "Freeport",
		"State" : "FL",
		"Zip" : "32439"
	},
	{
		"association_name" : "Amelia Lake Owners Association Inc 9-30-2022",
		"assoc_code" : "2227",
		"Address1" : None,
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Chapel Creek Owners Association Inc",
		"assoc_code" : "2240",
		"Address1" : "Redland Street",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : "36695"
	},
	{
		"association_name" : "Charleston Ridge Ph 3 Property Owners Association Inc",
		"assoc_code" : "2243",
		"Address1" : "8120 Biltmore Dr",
		"City" : "SARALAND",
		"State" : "AL",
		"Zip" : "36571"
	},
	{
		"association_name" : "Rosefield Owners Association Inc  2-28-2023",
		"assoc_code" : "2283",
		"Address1" : None,
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "The Woodlands At Saraland Phase Three Owners Association Inc   2-28-2023",
		"assoc_code" : "2311",
		"Address1" : None,
		"City" : "Saraland",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Sweetgrass Estates Owners Association Inc  1-8-2023",
		"assoc_code" : "2287",
		"Address1" : None,
		"City" : "Ocean Springs",
		"State" : "MS",
		"Zip" : None
	},
	{
		"association_name" : "Blueberry Hill Homeowners Association Inc  1-31-2023",
		"assoc_code" : "2235",
		"Address1" : None,
		"City" : "Irvington",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Chaparral Owners Association Inc  6-30-23",
		"assoc_code" : "2242",
		"Address1" : "Chaparral Ct",
		"City" : "Semmes",
		"State" : "AL",
		"Zip" : "36575"
	},
	{
		"association_name" : "Colleton Place Owners Association Inc  12-31-2022",
		"assoc_code" : "2246",
		"Address1" : None,
		"City" : "Semmes",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Sierra And Burlington Estates Owners Association Inc  6-30-23",
		"assoc_code" : "2289",
		"Address1" : "Burlington Estates Dr",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : "36608"
	},
	{
		"association_name" : "Southern Oaks Estates Property Owners Association Inc",
		"assoc_code" : "2290",
		"Address1" : "Southern Oaks Trail",
		"City" : "Grand Bay",
		"State" : "AL",
		"Zip" : "36541"
	},
	{
		"association_name" : "The Woodlands At Saraland Property Owners Association Inc 1-31-2023",
		"assoc_code" : "2310",
		"Address1" : None,
		"City" : "Saraland",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Villas At Point Clear Property Owners Association Inc",
		"assoc_code" : "2302",
		"Address1" : "Cardamel Ct",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Bayview II Condo Owners Associaton Inc",
		"assoc_code" : "2231",
		"Address1" : "Colony Drive",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "The Cottages At Point Clear Condominium Owners Association Inc  9-30-23",
		"assoc_code" : "2248",
		"Address1" : "17861 Section St",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Park's Edge Owners Association Inc",
		"assoc_code" : "2275",
		"Address1" : "Park's Edge Dr",
		"City" : "Orange Beach",
		"State" : "AL",
		"Zip" : "36561"
	},
	{
		"association_name" : "The Peninsula Master Association Inc",
		"assoc_code" : "2276",
		"Address1" : "Peninsula Blvd",
		"City" : "Gulf Shores",
		"State" : "AL",
		"Zip" : "36542"
	},
	{
		"association_name" : "The Village Of Tannin Association Inc",
		"assoc_code" : "2303",
		"Address1" : "Tannin Blvd.",
		"City" : "Orange Beach",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Waterside Resort Owners Association Inc  2-28-2023",
		"assoc_code" : "2306",
		"Address1" : None,
		"City" : "Gulf Shores",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "The Peninsula Property Owners Association Phase One Inc",
		"assoc_code" : "2277",
		"Address1" : "14 Bayside Ct",
		"City" : "Gulf Shores",
		"State" : "AL",
		"Zip" : "36542"
	},
	{
		"association_name" : "Seasons At Pendergrass Community Association Inc  5-31-24",
		"assoc_code" : "1320",
		"Address1" : "Pendergrass Farms Circle",
		"City" : "Pendergrass",
		"State" : "GA",
		"Zip" : "30567"
	},
	{
		"association_name" : "Brookhollow Village Townhomes Association Inc",
		"assoc_code" : "2160",
		"Address1" : "Ferentz Trace",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30071"
	},
	{
		"association_name" : "Mountain Oaks Community Association Inc.",
		"assoc_code" : "1471",
		"Address1" : "Mountain Oaks Parkway",
		"City" : "Stone Mountain",
		"State" : "GA",
		"Zip" : "30087"
	},
	{
		"association_name" : "Shaw Lake Homeowners Association, Inc",
		"assoc_code" : "2114",
		"Address1" : "Townpark Drive",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30144"
	},
	{
		"association_name" : "Terraces Of Dunwoody Condominium Association Inc",
		"assoc_code" : "234",
		"Address1" : "Dunwoody Park",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30338"
	},
	{
		"association_name" : "Ashford Chase Homeowners Assn  Inc",
		"assoc_code" : "1794",
		"Address1" : "Glenshire Place",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30338"
	},
	{
		"association_name" : "The Manchester-Westminster Condominium Association",
		"assoc_code" : "931",
		"Address1" : "Collier Rd NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Exeter Condominium Association, Inc.",
		"assoc_code" : "933",
		"Address1" : "Collier Road NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Bent Pines Villas Condominium Association, Inc.  2-12-23",
		"assoc_code" : "2173",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Henderson Creek Village Condominium Association , Inc.  3-31-25",
		"assoc_code" : "2181",
		"Address1" : "Henderson Creek Drive",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34114"
	},
	{
		"association_name" : "Naples Sunrise IV Inc  3-31-25",
		"assoc_code" : "2213",
		"Address1" : "Penny Lane",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34112"
	},
	{
		"association_name" : "Oxford Court Of Naples Condominium Association, Inc  12-31-2022",
		"assoc_code" : "2191",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "The Waterfront In Naples Condominium Association, Inc.",
		"assoc_code" : "2203",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Bridleton Homeowners Association, Inc.",
		"assoc_code" : "1655",
		"Address1" : "5670 Springbox Drive",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "River Mansions Property Owners Association, Inc.",
		"assoc_code" : "536",
		"Address1" : "3460 Mansions Pkwy",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "Deerings Community Association, Inc.",
		"assoc_code" : "1483",
		"Address1" : "6300 Deerings Hollow",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Leeshire Close Condominiums Inc",
		"assoc_code" : "2142",
		"Address1" : "6036 Leeshire Trace",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Asian Square Condominium Association Inc",
		"assoc_code" : "2135",
		"Address1" : "5150 Buford Highway NE",
		"City" : "Doraville",
		"State" : "GA",
		"Zip" : "30340"
	},
	{
		"association_name" : "Henderson Mill Condominium Association Inc - 08\/31\/22",
		"assoc_code" : "1673",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Arbors At Suwanee Terrace Community Association Inc",
		"assoc_code" : "1580",
		"Address1" : "291 Creek Manor Way",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "The Harris Orchards At Duluth Condominium, Inc.",
		"assoc_code" : "673",
		"Address1" : "3000 Orchard Ridge Cir",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "Medlock Corners Townhome Association, Inc",
		"assoc_code" : "698",
		"Address1" : "5190 Medlock Corners Dr",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Old Suwanee Crossing Homeowners Association, Inc.",
		"assoc_code" : "943",
		"Address1" : "3968 Oak Crossing Dr",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "McClure Place Homeowners Association, Inc.",
		"assoc_code" : "310",
		"Address1" : "3160 Dundee Ridge Way",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "Bellewood Condominium Association, Inc.",
		"assoc_code" : "1152",
		"Address1" : "Bellewood Ash NW Lane",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Hampton Ridge Homeowners Association Inc  11-30-23",
		"assoc_code" : "808",
		"Address1" : "4540 Ashmore Cir",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "Highcroft HOA",
		"assoc_code" : "1442",
		"Address1" : "3360 Highcroft Circle NW",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Arbors At Silver Trail Homeowners Association Inc.",
		"assoc_code" : "1525",
		"Address1" : "Arbor Creek Trail",
		"City" : "Dallas",
		"State" : "GA",
		"Zip" : "30157"
	},
	{
		"association_name" : "550 North Highland Townhome Association Inc.",
		"assoc_code" : "1958",
		"Address1" : "N Highland Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Virginia Place Townhome Association Inc   6-30-25",
		"assoc_code" : "1459",
		"Address1" : "Virginia Court",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Centennial Walk Homeowners Association Inc",
		"assoc_code" : "1474",
		"Address1" : "Centennial Pl",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Sandtown Center Homeowners Association, Inc",
		"assoc_code" : "455",
		"Address1" : "Sandrock Ln SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "Ivey Place On The Park Homeowners Association Inc",
		"assoc_code" : "1026",
		"Address1" : "Donaldson Park Drive",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Gates At Bouldercrest UOA Inc  1-31-2023",
		"assoc_code" : "804",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Paces Green Community Association Inc  6-30-23",
		"assoc_code" : "1734",
		"Address1" : "Tristan Dr SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Village Park Homeowners Association Inc",
		"assoc_code" : "1526",
		"Address1" : "Parish Ct",
		"City" : "Ellenwood",
		"State" : "GA",
		"Zip" : "30294"
	},
	{
		"association_name" : "Main Street Commons HOA",
		"assoc_code" : "389",
		"Address1" : "Macbeth Drive",
		"City" : "Hampton",
		"State" : "GA",
		"Zip" : "30228"
	},
	{
		"association_name" : "The Highland Building Condominium Association Inc",
		"assoc_code" : "1333",
		"Address1" : "Seminole Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Sawgrass Estates Neighborhood Association Inc",
		"assoc_code" : "1530",
		"Address1" : "Sawgrass Dr",
		"City" : "Hampton",
		"State" : "GA",
		"Zip" : "30228"
	},
	{
		"association_name" : "The Cove Condominium Association Inc  12-31-23",
		"assoc_code" : "1879",
		"Address1" : "Roswell Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Park At Sandy Springs Community Association, Inc.",
		"assoc_code" : "2125",
		"Address1" : "Roswell Rd NE",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Georgetown Square Townhome Association Inc - 08\/31\/2022",
		"assoc_code" : "1610",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Huntcliff Mews Homeowners Association",
		"assoc_code" : "1155",
		"Address1" : "Huntcliff NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30350"
	},
	{
		"association_name" : "Fairvue Plantation Homeowners Association, Inc",
		"assoc_code" : "1203",
		"Address1" : "Adelicia Hayes Court",
		"City" : "Gallatin",
		"State" : "TN",
		"Zip" : "37066"
	},
	{
		"association_name" : "Heritage Place At Cascade Condominium Association, Inc.",
		"assoc_code" : "353",
		"Address1" : "1212 Utoy Springs Rd SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "Laurel Springs Homeowners Association, Inc.",
		"assoc_code" : "1157",
		"Address1" : "Laurel Oak Drive",
		"City" : "SUWANEE",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "100 Bancroft Condominium Owners Association Inc  7-31-23",
		"assoc_code" : "2230",
		"Address1" : "100 N Bancroft St",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Arnold Place Association Inc  6-30-24",
		"assoc_code" : "2228",
		"Address1" : "6401 Cedar Bend Court",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Belmont Association Inc.",
		"assoc_code" : "1687",
		"Address1" : "33rd St S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35206"
	},
	{
		"association_name" : "Botanical Place Association, Inc.",
		"assoc_code" : "1688",
		"Address1" : "Abernathy Rd., NE",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Brookshire Place Condominium Owners Association, Inc.",
		"assoc_code" : "1689",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Hanover Court Condominium Association, Inc.  4-30-25",
		"assoc_code" : "1697",
		"Address1" : "Highland Ave",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Lockerbie Association, Inc.",
		"assoc_code" : "1704",
		"Address1" : "Annadale Crescent",
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : "35223"
	},
	{
		"association_name" : "Sterling Oaks Owners Association, Inc.",
		"assoc_code" : "1716",
		"Address1" : "Sterling Oaks Drive",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Hermitage Condominium Association Inc",
		"assoc_code" : "1930",
		"Address1" : "Shades Cliff Terrace",
		"City" : "Vestavia Hills",
		"State" : "AL",
		"Zip" : "35216"
	},
	{
		"association_name" : "Charmont Single Family Homeowners Association Inc  9-30-23",
		"assoc_code" : "2239",
		"Address1" : "Charmont Way",
		"City" : "Loxley",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Savannah Woods Property Owners Association Inc 12-31-2022",
		"assoc_code" : "2286",
		"Address1" : None,
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Willow Pointe Owners Association Inc  8-31-23",
		"assoc_code" : "2318",
		"Address1" : "Willow Pointe Dr",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "The Cottages Of Portico Condominium Owners Association Inc  9-30-23",
		"assoc_code" : "2247",
		"Address1" : None,
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Magnolia Beach Townhomes Owners Association Inc",
		"assoc_code" : "2268",
		"Address1" : "710 S Mobile Street",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "The Retreat At Tiawasee Property Owners Association Inc",
		"assoc_code" : "2285",
		"Address1" : "8663 Daintree Ct",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : "36526"
	},
	{
		"association_name" : "Woodlawn Phase Two Property Owners Association Inc  1-31-23",
		"assoc_code" : "2309",
		"Address1" : None,
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Golf Terrace Owners Association Inc  12-31-22",
		"assoc_code" : "2260",
		"Address1" : None,
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Savannah Woods Phase Two Owners Association Inc",
		"assoc_code" : "2298",
		"Address1" : "Old Highway 31 off US 31",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : "36527"
	},
	{
		"association_name" : "Apalachee Heritage Homeowners Association, Inc.",
		"assoc_code" : "1581",
		"Address1" : "Chadmon Court Trace",
		"City" : "Dacula",
		"State" : "GA",
		"Zip" : "30019"
	},
	{
		"association_name" : "Autumnbrooke Community Association, Inc.",
		"assoc_code" : "1234",
		"Address1" : "Harvest Ridge Circle",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Kedron Falls Townhome Owners Association Inc.",
		"assoc_code" : "1386",
		"Address1" : "Kiveton Dr",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Overlook At Old Atlanta Condominium Association Inc.",
		"assoc_code" : "2053",
		"Address1" : "Clubhouse Ridge",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Overlook At Old Atlanta Homeowners Association Inc.",
		"assoc_code" : "2054",
		"Address1" : "Clubhouse Ridge",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Overlook At Old Atlanta Master Association, Inc.",
		"assoc_code" : "2055",
		"Address1" : "Clubhouse Ridge",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Cambridge Community Association, Inc.",
		"assoc_code" : "1183",
		"Address1" : "Barton Place",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "Three Chimneys Farm Property Owners Association, Inc.",
		"assoc_code" : "1449",
		"Address1" : "Allaire Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Big Creek Township Homeowners Association Inc",
		"assoc_code" : "227",
		"Address1" : "Casey Valley Way",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Sterling On The Lake Community Association Inc.",
		"assoc_code" : "857",
		"Address1" : "Lake Sterling Blvd",
		"City" : "Flowery Branch",
		"State" : "GA",
		"Zip" : "30542"
	},
	{
		"association_name" : "Decatur Renaissance Master Condominium Association, Inc.",
		"assoc_code" : "435",
		"Address1" : "EAST PONCE DE LEON AVENUE",
		"City" : "DECATUR",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Decatur Renaissance Residential Condominium Association, Inc.",
		"assoc_code" : "436",
		"Address1" : "E. PONCE DE LEON AVE",
		"City" : "DECATUR",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Barony On Peachtree Condominium Association Inc",
		"assoc_code" : "1789",
		"Address1" : "2499 Peachtree Rd",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Chattahoochee Chase Condominium Association, Inc",
		"assoc_code" : "488",
		"Address1" : "1067 Riverbend Club Dr SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Vinings Overlook Townhome Association Inc  2-28-25",
		"assoc_code" : "1611",
		"Address1" : "2763 Loftview Square",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Enclave At Grant Park Homeowners Association, Inc",
		"assoc_code" : "433",
		"Address1" : "United Ave",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Reynoldstown Row Homeowners Association Inc",
		"assoc_code" : "1649",
		"Address1" : "151 Flat Shoals Avenue",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Park North Condominium Association, Inc",
		"assoc_code" : "517",
		"Address1" : "6000 Park Ave NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Villa Royale Condominium Association, Inc  7-31-24",
		"assoc_code" : "1779",
		"Address1" : "625 Coleman Street",
		"City" : "Hapeville",
		"State" : "GA",
		"Zip" : "30354"
	},
	{
		"association_name" : "Westchester Wiltshire Condominium Association, Inc",
		"assoc_code" : "568",
		"Address1" : "18 Collier Road NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Colony Park Citihomes Master Condominium Association Inc",
		"assoc_code" : "1407",
		"Address1" : "201 14th St NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Charleston Bay Homeowners Association., Inc.",
		"assoc_code" : "562",
		"Address1" : "3740 E Bay St",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "Springside Park Condominium Association, Inc.",
		"assoc_code" : "1398",
		"Address1" : "Dalrymple Road",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Gulf Place Cabanas Neighborhood Owners Association",
		"assoc_code" : "1905",
		"Address1" : "Spires Lane",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Gulf Place Community Owners Association Inc",
		"assoc_code" : "1907",
		"Address1" : "Spires Lane",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Gulf Place Courtyard Neighborhood Owners Association Inc",
		"assoc_code" : "1908",
		"Address1" : "Spires Lane",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Gulf Place Town Center Neighborhood Owner Association",
		"assoc_code" : "1909",
		"Address1" : "Town Center Loop",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Six Palms Neighborhood Owners Association",
		"assoc_code" : "1919",
		"Address1" : "Town Center Loop",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Gulf Place Merchants Inc 12-31-2024",
		"assoc_code" : "1934",
		"Address1" : "Laura Hamilton Blvd",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Gulf Place Town Center East Neighborhood Association",
		"assoc_code" : "1976",
		"Address1" : "Town Center Loop",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Somerset Homeowners Association, Inc.",
		"assoc_code" : "354",
		"Address1" : "Saxony Trace",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "The Enclave At Grandview  Homeowners Association, Inc.",
		"assoc_code" : "1656",
		"Address1" : "Tormeall Trace",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "The Park Condominium Homeowners Association Inc",
		"assoc_code" : "1602",
		"Address1" : "Park Ave SE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Kimball Farms Community Association Inc",
		"assoc_code" : "2010",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Newbury Village Homeowners Association, Inc.",
		"assoc_code" : "924",
		"Address1" : "Somerton Pl",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Preserve At Nesbit Ferry Townhome Assn  1-31-2023",
		"assoc_code" : "1771",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Park Place South Single Family Homeowners Assn Inc",
		"assoc_code" : "1332",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Glenridge Commons Homeowners Association Inc",
		"assoc_code" : "2094",
		"Address1" : "Glenridge Dr",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Westbury Square Townhouses Condominium Association Inc",
		"assoc_code" : "270",
		"Address1" : "Barfield Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Miller Trace Townhome Association, Inc.",
		"assoc_code" : "381",
		"Address1" : "Delachaise Way",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30071"
	},
	{
		"association_name" : "Arbor Bridge Homeowners Civic And Recreation Association, Inc",
		"assoc_code" : "494",
		"Address1" : "Arbor Bridge Ct",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "Rivermoore Park Community Association, Inc.  5-31-24",
		"assoc_code" : "755",
		"Address1" : "4845 Spring Park Circle",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "River Falls Community Association Inc",
		"assoc_code" : "1505",
		"Address1" : "905 Island Bluff Lane",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30518"
	},
	{
		"association_name" : "Essex House Condominium Association, Inc.     6-30-25",
		"assoc_code" : "1094",
		"Address1" : "Essex Avenue",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Lawler Lofts Condominium Association Inc",
		"assoc_code" : "2144",
		"Address1" : "Bradley Street",
		"City" : "Carrollton",
		"State" : "GA",
		"Zip" : "30117"
	},
	{
		"association_name" : "City Park Townhomes Unit Owners Association, Inc.",
		"assoc_code" : "1107",
		"Address1" : "Semel Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Magnolia Hall Condominium Association",
		"assoc_code" : "1160",
		"Address1" : "Johnson Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "State Street School Condominium Association, Inc",
		"assoc_code" : "429",
		"Address1" : "1041 State St NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30318"
	},
	{
		"association_name" : "Marion Place Homeowners Association Inc  3-31-23",
		"assoc_code" : "1297",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Summergrove Community Association, Inc.",
		"assoc_code" : "324",
		"Address1" : "Fairway Drive",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "Woodward Crossing Community Association Inc",
		"assoc_code" : "1322",
		"Address1" : "3477 Greyhawk Crossing",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30518"
	},
	{
		"association_name" : "Berringer Point Ca",
		"assoc_code" : "1623",
		"Address1" : "8365 Berringer Point Dr",
		"City" : "Gainesville",
		"State" : "GA",
		"Zip" : "30506"
	},
	{
		"association_name" : "Windermere Business Association, Inc",
		"assoc_code" : "445",
		"Address1" : "3860 Windermere Parkway",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Point Satellite Condominium Association Inc",
		"assoc_code" : "1240",
		"Address1" : "302 Satellite Blvd",
		"City" : "Suwannee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Enclave At Park Ridge Homeowners Association, Inc.  12-31-23",
		"assoc_code" : "1086",
		"Address1" : "3340 Pebble Ridge Ln",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Madison Park At Suwanee Town Center Condominium Association",
		"assoc_code" : "1176",
		"Address1" : "340 Town Center Avenue",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "The Preserve Homeowners Association, Inc.",
		"assoc_code" : "1577",
		"Address1" : "2002 Alderbrooke Ct NE",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30043"
	},
	{
		"association_name" : "Water Stone Crossing Community Association",
		"assoc_code" : "1739",
		"Address1" : "4672 Beacon Ridge Lane F",
		"City" : "Flowery Branch",
		"State" : "GA",
		"Zip" : "30542"
	},
	{
		"association_name" : "The Glen At Grandview Homeowners Association, Inc.",
		"assoc_code" : "365",
		"Address1" : "5290 West Price Road",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Deer Valley Community Association Inc",
		"assoc_code" : "282",
		"Address1" : "5130 Antler Ct",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Amelia Parc Homeowners Association, Inc.",
		"assoc_code" : "968",
		"Address1" : "3729 Rosecliff Trace NE",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Chattahoochee Run Community Association Inc  7-31-23",
		"assoc_code" : "2110",
		"Address1" : "1590 Chattahoochee Run Drive",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Seneca Farms Homeowners Association, Inc.",
		"assoc_code" : "392",
		"Address1" : "3151 Seneca Farm Ln",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Briarwood Field Owners Association, Inc.",
		"assoc_code" : "1095",
		"Address1" : "Field Way NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Wiltshire Condominium Association, Inc.",
		"assoc_code" : "778",
		"Address1" : "Lenox Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Collinswood Park Community Association, Inc",
		"assoc_code" : "1809",
		"Address1" : "Old Peachtree Road",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Townsend At Toco Hills Condominium Association Inc",
		"assoc_code" : "1891",
		"Address1" : "Townsend Court",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30329"
	},
	{
		"association_name" : "River Colony Community Association, Inc.",
		"assoc_code" : "364",
		"Address1" : "Raleigh Way NW",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30043"
	},
	{
		"association_name" : "Richmond Condominium Association, Inc.   5-31-24",
		"assoc_code" : "927",
		"Address1" : "Lenox Rd",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Kingston Homeowners Association, Inc.",
		"assoc_code" : "1723",
		"Address1" : "Jody Lane",
		"City" : "Lilburn",
		"State" : "GA",
		"Zip" : "30047"
	},
	{
		"association_name" : "Dunwoody-Woodlands Condo Assn  12-31-23",
		"assoc_code" : "1826",
		"Address1" : "Trentham Dr.",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Rolling Meadows Homeowners Association, Inc.",
		"assoc_code" : "805",
		"Address1" : "1001 Rolling Meadows Drive",
		"City" : "Loganville",
		"State" : "GA",
		"Zip" : "30052"
	},
	{
		"association_name" : "Highlands View Homeowners Association, Inc.",
		"assoc_code" : "321",
		"Address1" : "Stuart Castle Way SE",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30082"
	},
	{
		"association_name" : "Highlands Park Owners Assn  1-31-2023",
		"assoc_code" : "988",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Grove At Avondale Homeowners Association",
		"assoc_code" : "1650",
		"Address1" : "2826 Haven Ln.",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Emory Garden Condominium Association Inc",
		"assoc_code" : "1084",
		"Address1" : "1125 Clairemont Ave.",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "The Park At Emory Condominium Association",
		"assoc_code" : "711",
		"Address1" : "1639 Briarcliff Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Willow Park Condominium Association, Inc.",
		"assoc_code" : "1661",
		"Address1" : "417 Willow Ln",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Memorial & Dahlgren Owners Association",
		"assoc_code" : "1951",
		"Address1" : "1276 Dahlgren St SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "1421 Peachtree Condominium Association Inc.",
		"assoc_code" : "2045",
		"Address1" : "1421 Peachtree St NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Heritage Square Unit Owners Association Inc  3-31-23",
		"assoc_code" : "558",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Highland Unit Owners Association, Inc.",
		"assoc_code" : "633",
		"Address1" : "375 Highland Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Sycamore Square Condominium Association Inc",
		"assoc_code" : "1869",
		"Address1" : "18 Sycamore Square",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Kerala Gardens Community Association Inc",
		"assoc_code" : "1963",
		"Address1" : "1750 Tiruvalla Ct",
		"City" : "Statham",
		"State" : "GA",
		"Zip" : "30666"
	},
	{
		"association_name" : "Brookwood Heights At Ardmore Park Th",
		"assoc_code" : "1223",
		"Address1" : "Ardmore Court NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Ironside Homeowners Association Inc",
		"assoc_code" : "1850",
		"Address1" : "Amsterdam Ave. NE, Suite M",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Ansley At Piedmont Townhome Association Inc 11-30-2022",
		"assoc_code" : "1856",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Mystic Court Homeowners Association Inc.",
		"assoc_code" : "1330",
		"Address1" : "Mystic Court NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Shiloh Farms Homeowners Association Inc.  7-31-25",
		"assoc_code" : "1346",
		"Address1" : "Shiloh Rd E",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "Greenwood Lofts Condoominium Association, Inc  12-31-23",
		"assoc_code" : "1344",
		"Address1" : "Greenwood Ave",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Bradley House Condominium Association Inc",
		"assoc_code" : "2036",
		"Address1" : "3501 Roswell Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Centennial Park North Townhomes Association, Inc",
		"assoc_code" : "450",
		"Address1" : "Centennial Olympic Park Dr NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Park Place South Condominium Association, Inc  12-31-2022",
		"assoc_code" : "402",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "The Ivys Condominium Association, Inc",
		"assoc_code" : "598",
		"Address1" : "Ivy Gates NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Machine Shop Lofts Condominium Association, Inc.",
		"assoc_code" : "991",
		"Address1" : "A Peters St SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Ivy Springs Townhome Oa",
		"assoc_code" : "1790",
		"Address1" : "Ivy Spring Dr SE",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Belmonte Hills Owners' Association Inc.",
		"assoc_code" : "1282",
		"Address1" : "Belmonte Cir SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30311"
	},
	{
		"association_name" : "Sweetwater Homeowners Association, Inc",
		"assoc_code" : "2003",
		"Address1" : "Forest Glen Way",
		"City" : "Lithia Springs",
		"State" : "GA",
		"Zip" : "30122"
	},
	{
		"association_name" : "Morningside Wood Hoa, Inc.",
		"assoc_code" : "791",
		"Address1" : "747 Hillpine Terrace",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Lofts At The Park II Condominium Association Inc",
		"assoc_code" : "1625",
		"Address1" : "Piedmont Ave",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Ansley-Monroe Villas Condominium Association Inc",
		"assoc_code" : "1969",
		"Address1" : "Ansley Villas Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "150 Walker Street Condominium Association Inc",
		"assoc_code" : "2145",
		"Address1" : "Walker St SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Talley Street Lofts Condominium Association, Inc.",
		"assoc_code" : "1097",
		"Address1" : "2630 Talley Street",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "M West II Homeowners Association 11-30-2022",
		"assoc_code" : "1186",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Residences At Trilith Homeowners Association Inc",
		"assoc_code" : "1756",
		"Address1" : "Heatherden Avenue",
		"City" : "Fayetteville",
		"State" : "GA",
		"Zip" : "30214"
	},
	{
		"association_name" : "Collier House Condominium Association, Inc.",
		"assoc_code" : "971",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Southpark International Owners Association, Inc",
		"assoc_code" : "2000",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Bentley Ridge Community Association Inc",
		"assoc_code" : "2002",
		"Address1" : "Bentley Drive",
		"City" : "Union City",
		"State" : "GA",
		"Zip" : "30213"
	},
	{
		"association_name" : "Poplar Preserve Homeowners Association Inc  7-31-23",
		"assoc_code" : "2056",
		"Address1" : "Poplar Road & Pate Road",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "Heritage Pointe Community Association",
		"assoc_code" : "766",
		"Address1" : "565 Reed Street",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Eastlake Townhomes At Summergrove Owners Association Inc",
		"assoc_code" : "1025",
		"Address1" : "Corbel Way",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "Brownstones At Honour Homeowners Association, Inc.",
		"assoc_code" : "428",
		"Address1" : "HONOUR AVE NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Farmhouses At Ormewood Park Hoa",
		"assoc_code" : "1803",
		"Address1" : "DELMAR AVENUE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Hanover Midtown Master Condominium Association, Inc.",
		"assoc_code" : "2026",
		"Address1" : "7th St NE & Juniper St NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Deerings Meadow Community Association, Inc.",
		"assoc_code" : "543",
		"Address1" : "6200 Meadow Run Ct",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Prescott Ridge Condominium Association, Inc  5-31-23",
		"assoc_code" : "987",
		"Address1" : "3792 Prescott Ridge Circle",
		"City" : "Clarkston",
		"State" : "GA",
		"Zip" : "30021"
	},
	{
		"association_name" : "Water Oak Estates Community Association Inc.  9-30-23",
		"assoc_code" : "2159",
		"Address1" : "1536 Wilson Manor Circle SE",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30045"
	},
	{
		"association_name" : "Liberty Hampshire Place Homeowners Association Inc",
		"assoc_code" : "1745",
		"Address1" : "3237 Claudia Court",
		"City" : "Peachtree Corners",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "North Forke Plantation Homeowners Association",
		"assoc_code" : "1352",
		"Address1" : "1141 Gulfport Run",
		"City" : "Grayson",
		"State" : "GA",
		"Zip" : "30017"
	},
	{
		"association_name" : "St Johns Park Homeowners Association, Inc.",
		"assoc_code" : "1224",
		"Address1" : "375 Safe Water Cove",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30043"
	},
	{
		"association_name" : "Homeowners Association Of Lake Forest, Inc.",
		"assoc_code" : "1795",
		"Address1" : "6155 Broadwater Trial",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Summerwind Community Association Inc - 09\/30\/2022",
		"assoc_code" : "2066",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Enclave At Stonehaven At Sugarloaf Neighborhood Association Inc.",
		"assoc_code" : "2091",
		"Address1" : "1518 Glenhaven Way NW",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30043"
	},
	{
		"association_name" : "Avocet Property Owners Association, Inc.",
		"assoc_code" : "1418",
		"Address1" : "Avocet Ct.",
		"City" : "Peachtree Corners",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Princeton Crossing Homeowners Association Inc. 11-30-2022",
		"assoc_code" : "1287",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "2727 Association Inc",
		"assoc_code" : "1855",
		"Address1" : "Highland Ave,",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Talisi Cove Owners Association Inc",
		"assoc_code" : "1881",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Brookhill Landing Homeowners Association Inc",
		"assoc_code" : "2224",
		"Address1" : "Roy Long Road",
		"City" : "Athens",
		"State" : "AL",
		"Zip" : "35611"
	},
	{
		"association_name" : "Innsbrooke Homeowners Association Inc",
		"assoc_code" : "1764",
		"Address1" : "Joy Circle",
		"City" : "Pinson",
		"State" : "AL",
		"Zip" : "35126"
	},
	{
		"association_name" : "Kennebec Owners Association  3-31-23",
		"assoc_code" : "1782",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Villages Of Pike Road Homeowners Association Inc  8-31-23",
		"assoc_code" : "2007",
		"Address1" : "Crossroads Pass",
		"City" : "Pike Road",
		"State" : "AL",
		"Zip" : "36064"
	},
	{
		"association_name" : "Fox Creek Homeowners Association Inc  3-31-23",
		"assoc_code" : "2037",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Townsend Place Owners Association Inc.  7-31-23",
		"assoc_code" : "2096",
		"Address1" : "Tobin Lane",
		"City" : "Hazel Green",
		"State" : "AL",
		"Zip" : "35750"
	},
	{
		"association_name" : "Links At Canebrake Owners Association Inc.   2-28-2023",
		"assoc_code" : "2097",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Overlook Association Inc",
		"assoc_code" : "2103",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Cahaba Village Association, Inc.",
		"assoc_code" : "2030",
		"Address1" : "Cahaba Village Place",
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : "35243"
	},
	{
		"association_name" : "Morningside Owners Association",
		"assoc_code" : "1705",
		"Address1" : "Morningside Circle",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35213"
	},
	{
		"association_name" : "The Townes Of English Village Association, Inc.",
		"assoc_code" : "1717",
		"Address1" : "Olde English Lane",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35223"
	},
	{
		"association_name" : "Grand Pointe Homeowners Association, Inc",
		"assoc_code" : "1927",
		"Address1" : "Grand Pointe Blvd",
		"City" : "Northport",
		"State" : "AL",
		"Zip" : "35475"
	},
	{
		"association_name" : "Deerfoot Pointe Homeowners Association Inc",
		"assoc_code" : "2022",
		"Address1" : "Deerfoot Drive",
		"City" : "Pinson",
		"State" : "AL",
		"Zip" : "35126"
	},
	{
		"association_name" : "Cornerstones At Oxmoor Valley Association, Inc",
		"assoc_code" : "1964",
		"Address1" : "Cornerstone Ct",
		"City" : "Bessemer",
		"State" : "AL",
		"Zip" : "35022"
	},
	{
		"association_name" : "Creekview OA",
		"assoc_code" : "2008",
		"Address1" : "Rock Terrace Circle",
		"City" : "Helena",
		"State" : "AL",
		"Zip" : "35080"
	},
	{
		"association_name" : "Reserve At The Highlands Homeowners Association Inc",
		"assoc_code" : "2009",
		"Address1" : "Mountain Laurel Circle",
		"City" : "Moody",
		"State" : "AL",
		"Zip" : "35004"
	},
	{
		"association_name" : "Winslow Parc Association Inc  6-30-23",
		"assoc_code" : "1988",
		"Address1" : "Winslow Crest,",
		"City" : "Trussville",
		"State" : "AL",
		"Zip" : "35173"
	},
	{
		"association_name" : "Sangria Condominium Association, Inc.",
		"assoc_code" : "2033",
		"Address1" : "Arlington Crescent",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "River Glen Homeowners Association Inc",
		"assoc_code" : "1246",
		"Address1" : "Alandee Street",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37214"
	},
	{
		"association_name" : "Abington Ridge Homeowners Association Inc",
		"assoc_code" : "1372",
		"Address1" : "Tullamore Court",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37067"
	},
	{
		"association_name" : "Brentwood Country Club Homeowners Association, Inc",
		"assoc_code" : "1892",
		"Address1" : "5123 Country Club Drive",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37027"
	},
	{
		"association_name" : "Parkvue Village Homeowners Association Inc",
		"assoc_code" : "1986",
		"Address1" : "Alex Overlook Way,",
		"City" : "Clarksville,",
		"State" : "TN",
		"Zip" : "37043"
	},
	{
		"association_name" : "Falcon Creek Homeowners Association",
		"assoc_code" : "1884",
		"Address1" : "Upland Drive,",
		"City" : "Franklin",
		"State" : "TN",
		"Zip" : "37067"
	},
	{
		"association_name" : "View At Brentwood Pointe, Inc.",
		"assoc_code" : "1750",
		"Address1" : "Brentwood Pointe",
		"City" : "Franklin",
		"State" : "TN",
		"Zip" : "37067"
	},
	{
		"association_name" : "Townhomes Of Riverbridge Homeowners Association Inc",
		"assoc_code" : "1853",
		"Address1" : "Harpeth Springs Drive",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37221"
	},
	{
		"association_name" : "Barrington Owners Association, Inc.",
		"assoc_code" : "1357",
		"Address1" : "Creek Bluff Way",
		"City" : "Martinez",
		"State" : "GA",
		"Zip" : "30907"
	},
	{
		"association_name" : "Brighton Landing Homeowners Association, Inc  12-31-23",
		"assoc_code" : "1675",
		"Address1" : "Brighton Landing Dr.",
		"City" : "Grovetown",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Amherst Property Owners Association Inc.  12\/7\/2022",
		"assoc_code" : "1821",
		"Address1" : None,
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Brookhaven Heights Townhomes Association, Inc.",
		"assoc_code" : "1399",
		"Address1" : "2440 Brookhaven Heights Court",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Preserve At Dove Creek Homeowner Association, Inc.  8-31-23",
		"assoc_code" : "2158",
		"Address1" : "1589 Hog Mountain Road",
		"City" : "Statham",
		"State" : "GA",
		"Zip" : "30666"
	},
	{
		"association_name" : "Caroleton Townhomes Association Inc.  1-31-2023",
		"assoc_code" : "2208",
		"Address1" : None,
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Fox Run Property Owners Association Inc  6-30-23",
		"assoc_code" : "2216",
		"Address1" : "Fox Run Circle",
		"City" : "Brunswick",
		"State" : "GA",
		"Zip" : "31525"
	},
	{
		"association_name" : "Crawford Creek Community Association, Inc.  1-31-2023",
		"assoc_code" : "1364",
		"Address1" : None,
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Orchid Isles Homeowner Association Inc  7-31-23",
		"assoc_code" : "1979",
		"Address1" : "Orchid Lane",
		"City" : "Savannah",
		"State" : "GA",
		"Zip" : "31419"
	},
	{
		"association_name" : "East Village Flats Condominium Inc",
		"assoc_code" : "1984",
		"Address1" : "575 Flat Shoals Avenue SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Brighton Master Assn  1-31-2023",
		"assoc_code" : "1754",
		"Address1" : None,
		"City" : "Evans",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Caroleton Association, Inc  1-31-2023",
		"assoc_code" : "1758",
		"Address1" : None,
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Orchid Isles East Townhomes Homeowners Association, Inc.  2-28-2023",
		"assoc_code" : "2119",
		"Address1" : None,
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Emerson At Crawford Creek Homeowners Association Inc  1-31-2023",
		"assoc_code" : "1982",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Vinings Pointe Homeowners Association, Inc.",
		"assoc_code" : "1145",
		"Address1" : "1200 Bickham Way",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Heritage Green Homeowners Association Inc  6-30-23",
		"assoc_code" : "1570",
		"Address1" : "Norfolk Green Circle",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37421"
	},
	{
		"association_name" : "Eastwood Village Homeowners Association Inc.  11-30-23",
		"assoc_code" : "2205",
		"Address1" : "Greenwood Avenue",
		"City" : "Nashville",
		"State" : "TN",
		"Zip" : "37206"
	},
	{
		"association_name" : "Canterbury Hall Condominium Association, Inc.",
		"assoc_code" : "2127",
		"Address1" : "Paragon Mills Rd",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37211"
	},
	{
		"association_name" : "Wetherbrooke Neighborhood Association, Inc.  3-31-23",
		"assoc_code" : "1249",
		"Address1" : "Todd Preis Drive",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37221"
	},
	{
		"association_name" : "Fairhope Falls Owners Association Inc",
		"assoc_code" : "2255",
		"Address1" : "21644 Gullfoss St",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Fox Hollow Property Owners Association Inc   10-31-24",
		"assoc_code" : "2257",
		"Address1" : "Cromwell Ave.",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Summer Salt Owners Association Inc  4-30-24",
		"assoc_code" : "2297",
		"Address1" : "Pepper Ln",
		"City" : "Orange Beach",
		"State" : "AL",
		"Zip" : "36561"
	},
	{
		"association_name" : "Dorsey Woods Property Owners Association Inc",
		"assoc_code" : "2250",
		"Address1" : "Chaucer Ave.",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : "36526"
	},
	{
		"association_name" : "Heather Terrace Property Owners Association Inc   1-31-25",
		"assoc_code" : "2261",
		"Address1" : "Majesty Lp",
		"City" : "Foley",
		"State" : "AL",
		"Zip" : "36535"
	},
	{
		"association_name" : "Shore Acres Owners Association Inc  6-30-24",
		"assoc_code" : "2288",
		"Address1" : "Surry Lane",
		"City" : "Orange Beach",
		"State" : "AL",
		"Zip" : "36561"
	},
	{
		"association_name" : "Turnberry Crossing Owners Association Inc",
		"assoc_code" : "2300",
		"Address1" : "Impala Drive",
		"City" : "Foley",
		"State" : "AL",
		"Zip" : "36535"
	},
	{
		"association_name" : "The Villages At Arbor Walk Homeowners Associaton Inc",
		"assoc_code" : "2301",
		"Address1" : "Langley Ave.",
		"City" : "Foley",
		"State" : "AL",
		"Zip" : "36535"
	},
	{
		"association_name" : "Old Norcross Regency Condominium Association Inc",
		"assoc_code" : "1375",
		"Address1" : "Hartright Bend Court",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "Kingston Gate Hoa Assn  12-31-23",
		"assoc_code" : "859",
		"Address1" : "Kingston Gate Cove",
		"City" : "Chamblee",
		"State" : "GA",
		"Zip" : "30341"
	},
	{
		"association_name" : "Weatherstone Park Homeowners Association, Inc.  8-31-23",
		"assoc_code" : "947",
		"Address1" : "2153 Oaks Falls Lanr",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "The Ridge Club, Inc.",
		"assoc_code" : "871",
		"Address1" : "9505 Stoney Ridge Ln",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Trade Winds Condominium Association Inc",
		"assoc_code" : "272",
		"Address1" : "3405 Tradewinds Dr",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Henderson Place Condominium Association Inc",
		"assoc_code" : "1731",
		"Address1" : "2031 Henderson Circle",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Roswell Court Condominium Association, Inc.",
		"assoc_code" : "731",
		"Address1" : "100 Roswell Court NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Haverford Place Homeowners Association, Inc",
		"assoc_code" : "695",
		"Address1" : "236 Harbins Rd NW",
		"City" : "Lilburn",
		"State" : "GA",
		"Zip" : "30047"
	},
	{
		"association_name" : "Carlton Condominium Association Inc",
		"assoc_code" : "2004",
		"Address1" : "Highland Lane",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Vinings Estates Community Association, Inc.",
		"assoc_code" : "1376",
		"Address1" : "Abbey Park Lane",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Cascade Parc Property Owners Association",
		"assoc_code" : "288",
		"Address1" : "3028 Imperial Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30311"
	},
	{
		"association_name" : "Ashford Lake Condominium Association, Inc.  12-31-24",
		"assoc_code" : "566",
		"Address1" : "3774 Ashford Lake Ct NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Ashford Park Condominium Association, Inc",
		"assoc_code" : "588",
		"Address1" : "2941 Caldwell Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Fields At Druid Hills Community Association Inc",
		"assoc_code" : "2206",
		"Address1" : "1141 Druid Fields Ct",
		"City" : "DECATUR",
		"State" : "GA",
		"Zip" : "30033"
	},
	{
		"association_name" : "Wetherbrooke Community Association Inc",
		"assoc_code" : "244",
		"Address1" : "Hornell Lane",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30082"
	},
	{
		"association_name" : "Regency Pointe Neighborhood Association, Inc",
		"assoc_code" : "1336",
		"Address1" : "1181 Arborpark Lane",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Sheridan Hills Parc Condominium Association, Inc.",
		"assoc_code" : "1093",
		"Address1" : "25 Sheridan Dr NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Retreat At Anneewakee Homeowners Association Inc.",
		"assoc_code" : "812",
		"Address1" : "3605 Village Pkwy",
		"City" : "Douglasville",
		"State" : "GA",
		"Zip" : "30135"
	},
	{
		"association_name" : "Vinings Main Office Condominium Association Inc",
		"assoc_code" : "1397",
		"Address1" : "3621 Vinings Slope SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Cascades Townhome Association Inc",
		"assoc_code" : "1839",
		"Address1" : "3515 Benjamin E. Mays Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "Roxboro Place Homeowners Association, Inc.",
		"assoc_code" : "1402",
		"Address1" : "3475 Roxboro Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30326"
	},
	{
		"association_name" : "Waterside At Peachtree Condominium Association Inc  3-31-24",
		"assoc_code" : "219",
		"Address1" : "115 Peachtree Memorial Dr NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Atlanta Georgetown Condominium Association  6-30-23",
		"assoc_code" : "1773",
		"Address1" : "Colonial Way",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30341"
	},
	{
		"association_name" : "Highland Villa Homeowners Association, Inc.  2-28-25",
		"assoc_code" : "1644",
		"Address1" : None,
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : None
	},
	{
		"association_name" : "Hickory Hollow Condominium Association Inc",
		"assoc_code" : "1058",
		"Address1" : "1 Ash Court",
		"City" : "Antioch",
		"State" : "TN",
		"Zip" : "37013"
	},
	{
		"association_name" : "Aarons Cress Homeowners Association, Inc.",
		"assoc_code" : "1852",
		"Address1" : "CENTRAL COURT",
		"City" : "HERMITAGE",
		"State" : "TN",
		"Zip" : "37066"
	},
	{
		"association_name" : "Telfair Homeowners Association, Inc.  7-31-25",
		"assoc_code" : "1629",
		"Address1" : "Wrightsboro Road",
		"City" : "Grovetown",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Cloister Owners Association  11-30-23",
		"assoc_code" : "1608",
		"Address1" : "Emma Neuhoff Ct",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37205"
	},
	{
		"association_name" : "Mill Park Homeowners Association Inc  3-31-24",
		"assoc_code" : "1975",
		"Address1" : "HICKORY HOLLOW PKWY",
		"City" : "ANTIOCH",
		"State" : "TN",
		"Zip" : "37013"
	},
	{
		"association_name" : "Rutledge House Condominium Association Inc",
		"assoc_code" : "2083",
		"Address1" : "MIDDLETON ST.",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37210"
	},
	{
		"association_name" : "Cameron Glen Homeowners Association Inc   8-31-24",
		"assoc_code" : "1478",
		"Address1" : "Cameron Creek",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30062"
	},
	{
		"association_name" : "Barrett Creek Community Association, Inc.",
		"assoc_code" : "1620",
		"Address1" : "Barrett Creek Parkway",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "The Aberdeen Condominium Association Inc",
		"assoc_code" : "1413",
		"Address1" : "Paces Ferry Rd SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Crown Candy Lofts Condominium Association Inc",
		"assoc_code" : "1233",
		"Address1" : "320 MLK Jr Dr SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Inman Mews Condominium Association",
		"assoc_code" : "775",
		"Address1" : "799 Inman Mews Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Lofts At The Park I Condominium Association Inc",
		"assoc_code" : "1947",
		"Address1" : "206 11th St NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Briary Condominium Association, Inc",
		"assoc_code" : "569",
		"Address1" : "Peachtree Road NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Wesley Hall Homeowners Association, Inc",
		"assoc_code" : "680",
		"Address1" : "4231 Wesley Hall Court",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30035"
	},
	{
		"association_name" : "Woodward Hills Unit Two Townhome Associations, Inc.",
		"assoc_code" : "2112",
		"Address1" : "Rockaway Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Parkside Estates Home Owners Association Inc",
		"assoc_code" : "2210",
		"Address1" : "Parkside Drive NE and Dresden Dr NE",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30076"
	},
	{
		"association_name" : "Gates Of Braselton Community Association, Inc  11-30-24",
		"assoc_code" : "1212",
		"Address1" : "2460 Hopehaven Way",
		"City" : "Hoschton",
		"State" : "GA",
		"Zip" : "30548"
	},
	{
		"association_name" : "Dunhill At Sandy Springs Condominium Association Inc  8-31-24",
		"assoc_code" : "1985",
		"Address1" : "6890 Peachtree Dunwoody Rd",
		"City" : "SANDY SPRINGS",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Glenwood Park Pool Community Association Inc",
		"assoc_code" : "1174",
		"Address1" : "1 Glenwood Park Pool",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Dupont Commons Homeowners Association, Inc.",
		"assoc_code" : "1443",
		"Address1" : "1651 Barfield Run NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30318"
	},
	{
		"association_name" : "Glenwood Park Community Assn",
		"assoc_code" : "245",
		"Address1" : "Hamilton St SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "The Glenwood Park Town Center Condominium Association, Inc.",
		"assoc_code" : "246",
		"Address1" : "928 Garrett St,",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Glenwood Park Comm - Parking",
		"assoc_code" : "247",
		"Address1" : "459 Hamilton St SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Timber Lake Community Association Inc",
		"assoc_code" : "291",
		"Address1" : "110 Briar Meadow Court",
		"City" : "Fayetteville",
		"State" : "GA",
		"Zip" : "30215"
	},
	{
		"association_name" : "Ponce Place Condominium Association, Inc.",
		"assoc_code" : "1751",
		"Address1" : "785 Ponce De Leon Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Stonebridge At Newnan Crossing Homeowners Association, Inc.",
		"assoc_code" : "1510",
		"Address1" : "8 Boulder Bend",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "Stonebridge Owners Association, Inc.",
		"assoc_code" : "1553",
		"Address1" : "253 Granite Way",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "The Healey Condominium Association, Inc.",
		"assoc_code" : "1141",
		"Address1" : "FORSYTH ST",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30303"
	},
	{
		"association_name" : "William Oliver Condo Assn Inc",
		"assoc_code" : "1820",
		"Address1" : "PEACHTREE STREET",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30303"
	},
	{
		"association_name" : "Stonecrest Estates Homeowners Association, Inc.",
		"assoc_code" : "318",
		"Address1" : "Glenridge Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Grove Park Homeowners Association Inc",
		"assoc_code" : "2133",
		"Address1" : "Grove Dr NW",
		"City" : "Acworth",
		"State" : "GA",
		"Zip" : "30101"
	},
	{
		"association_name" : "Glen At Cascading Palms Homeowners Association Inc",
		"assoc_code" : "2157",
		"Address1" : "6900 Chilkat Ct SW",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "WR Master Owners Association Inc",
		"assoc_code" : "1889",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Highlands Grove Office Condominium Association Inc",
		"assoc_code" : "1574",
		"Address1" : "Highlands Parkway",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30082"
	},
	{
		"association_name" : "Villas Condominium Association Inc",
		"assoc_code" : "1949",
		"Address1" : "840 Searramonte Dr.",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30068"
	},
	{
		"association_name" : "Crabapple Commons Townhome Association, Inc.",
		"assoc_code" : "334",
		"Address1" : "Wellwood Court",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Brierfield Homeowners Association Inc",
		"assoc_code" : "1273",
		"Address1" : "Oakvale Rise",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Greer Park Homeowners Association Inc  4-30-23",
		"assoc_code" : "2052",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Elan Hall Homeowners Association, Inc",
		"assoc_code" : "1197",
		"Address1" : "Elan Court",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Atherton Park Community Association, Inc.",
		"assoc_code" : "1780",
		"Address1" : "Old Alabama Rd",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30076"
	},
	{
		"association_name" : "Polo Golf & Country Club Homeowners Association, Inc.",
		"assoc_code" : "2104",
		"Address1" : "Majors Rd",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Holbrook Farm Homeowners Association Inc",
		"assoc_code" : "2146",
		"Address1" : "Bently Road",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Trinity Park Homeowners Association, Inc.",
		"assoc_code" : "2167",
		"Address1" : "Settlement Road",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Stephens Point Homeowners Association Inc  4-30-24",
		"assoc_code" : "1933",
		"Address1" : "5006 Mariners Way",
		"City" : "Gainesville",
		"State" : "GA",
		"Zip" : "30504"
	},
	{
		"association_name" : "Emerson On Krog Homeowners Association Inc",
		"assoc_code" : "1978",
		"Address1" : "Krog Street NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Fayette Meadows Community Association, Inc.",
		"assoc_code" : "2051",
		"Address1" : "Jimmie Mayfield Blvd & Helen Sams Pkwy",
		"City" : "Fayetteville",
		"State" : "GA",
		"Zip" : "30214"
	},
	{
		"association_name" : "Pendergrass Glen Homeowners Association Inc.  4-30-24",
		"assoc_code" : "2062",
		"Address1" : "Blue River Ct",
		"City" : "Pendergrass",
		"State" : "GA",
		"Zip" : "30567"
	},
	{
		"association_name" : "Park 108 Condominium Association Inc  9-21-23",
		"assoc_code" : "2071",
		"Address1" : "Park Place & 221 East Lake Drive",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Ammersee Lakes Property Owners Association, Inc.",
		"assoc_code" : "928",
		"Address1" : "Breitbrunn Chase",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Arbor Chase Community Association, Inc.",
		"assoc_code" : "1571",
		"Address1" : "Arbor Song Ct.",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Saddlebrook Glen Community Association, Inc",
		"assoc_code" : "1757",
		"Address1" : "Saddlebrook Glen Dr.",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "The Bluffs Community Assciation Inc  2-29-24",
		"assoc_code" : "1775",
		"Address1" : "Bluff Valley Cir.",
		"City" : "Gainesville",
		"State" : "GA",
		"Zip" : "30504"
	},
	{
		"association_name" : "Corporate Commons Condominium Association, Inc",
		"assoc_code" : "423",
		"Address1" : "Roswell Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Ardsley Park Community Association, Inc  3-31-25",
		"assoc_code" : "412",
		"Address1" : "Ardlsey Ln",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "Sheridan Parc Condominium Association Inc. 12-31-2022",
		"assoc_code" : "717",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Park Shore Homeowners Association, Inc.",
		"assoc_code" : "2077",
		"Address1" : "130 Park Shore Dr",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "AHOA Inc., dba Ashebrooke HOA",
		"assoc_code" : "1430",
		"Address1" : "Miles Way",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Greatwood Glen Hoa Inc",
		"assoc_code" : "1520",
		"Address1" : "Greatwood Hollow",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "Overture At Encore Neighborhood Association Inc.",
		"assoc_code" : "2060",
		"Address1" : "Altissimo Drive",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30009"
	},
	{
		"association_name" : "Blakeley Forest Homeowners Association Inc  9-30-23",
		"assoc_code" : "2234",
		"Address1" : "7125 Blakely Forest Blvd",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : "36527"
	},
	{
		"association_name" : "Canaan Place Property Owners Association Inc",
		"assoc_code" : "2249",
		"Address1" : "Alabaster Dr",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Gayfer Court Condominium Owners Association Inc  10-31-23",
		"assoc_code" : "2259",
		"Address1" : "Gayfer Ct",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Olde Church Street Condominium Owners Association Inc",
		"assoc_code" : "2273",
		"Address1" : "50 S Church Street",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Osprey Ridge Condominium Owners Association Inc  2-28-2023",
		"assoc_code" : "2274",
		"Address1" : None,
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Gaineswood Property Owners Association Inc  2-28-2023",
		"assoc_code" : "2258",
		"Address1" : None,
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "The Historic Malbis Property Owners Association Inc  4-30-23",
		"assoc_code" : "2262",
		"Address1" : None,
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Rileywood Property Owners Association Inc  3-31-23",
		"assoc_code" : "2280",
		"Address1" : None,
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Summer Oaks Property Owners Association Inc",
		"assoc_code" : "2296",
		"Address1" : "Summer Oaks Dr.",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : "36526"
	},
	{
		"association_name" : "Oldfield Condominium Association Inc",
		"assoc_code" : "1991",
		"Address1" : "3883 Rogers Bridge Rd.",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Triple Crown Homeowners Association Inc",
		"assoc_code" : "2013",
		"Address1" : "14010 Triple Crown Court",
		"City" : "Milton",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Liberty Lofts And Townhomes Association Inc  9-30-23",
		"assoc_code" : "1928",
		"Address1" : "1131 Alpharetta St",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Sentinel On The River Hoa And Rec Assn",
		"assoc_code" : "1052",
		"Address1" : "100 Larne C",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30076"
	},
	{
		"association_name" : "Virginia Hall Condo Assn",
		"assoc_code" : "1816",
		"Address1" : "866 Briarcliff Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Unison Townhomes Condominium Association, Inc  12-31-23",
		"assoc_code" : "453",
		"Address1" : "2410 Dresden Parc Circle NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30345"
	},
	{
		"association_name" : "Vickery Falls Townhome Association Inc",
		"assoc_code" : "2148",
		"Address1" : "200 Vickery Falls Dr",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Coventry Property Owners Association, Inc.",
		"assoc_code" : "393",
		"Address1" : "5205 Tudor Hills Ln",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "The Morningside On Highland Condominium Association, Inc.",
		"assoc_code" : "1463",
		"Address1" : "N Highland Ave",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Treetop Community Owners Association",
		"assoc_code" : "1922",
		"Address1" : "Silver Maple Drive",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Treetop Residential Owners Association Inc",
		"assoc_code" : "1923",
		"Address1" : "Silver Maple Drive",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Greenway Park Owners Association  5-31-24",
		"assoc_code" : "1903",
		"Address1" : "Hiker Street",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Gulf Trace Owners Association",
		"assoc_code" : "1910",
		"Address1" : "Gulf Shore Drive",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Ridgewalk Homeowners Association Inc",
		"assoc_code" : "1917",
		"Address1" : "Ridgewalk Circle",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Cottages At Eastern Lake Owners Association, Inc",
		"assoc_code" : "1925",
		"Address1" : "Eastern Lake Court",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Maegans Ridge Property Owners Association Inc.  9-30-23",
		"assoc_code" : "2093",
		"Address1" : "Maegan's Ridge Rd",
		"City" : "Panama City",
		"State" : "FL",
		"Zip" : "32404"
	},
	{
		"association_name" : "Marvelle Homeowners Association Inc",
		"assoc_code" : "1838",
		"Address1" : "Gunter St",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30060"
	},
	{
		"association_name" : "Woodland Chase HOA INC",
		"assoc_code" : "2034",
		"Address1" : "Chaseford Lane SW",
		"City" : "Powder Springs",
		"State" : "GA",
		"Zip" : "30127"
	},
	{
		"association_name" : "Parkview Meadows Hoa, Inc.",
		"assoc_code" : "728",
		"Address1" : "Blackwatch Cir SW",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30008"
	},
	{
		"association_name" : "Parkside Meadows Homeowners Association, Inc",
		"assoc_code" : "1870",
		"Address1" : "4200 Dallas Hwy",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30064"
	},
	{
		"association_name" : "The Ridge At Vinings Estates Townhome Association",
		"assoc_code" : "1090",
		"Address1" : "5000 Vinings Estates Place",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Sharps Vinyard Homeowner Association Inc",
		"assoc_code" : "1878",
		"Address1" : "Lila Way",
		"City" : "Cartersville",
		"State" : "GA",
		"Zip" : "30120"
	},
	{
		"association_name" : "1015 Piedmont Condo Association",
		"assoc_code" : "1741",
		"Address1" : "Piedmont Ave",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Carlyle Woods Condominium Association Inc  4-30-23",
		"assoc_code" : "214",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Renaissance Park II Condominium Association, Inc.",
		"assoc_code" : "1762",
		"Address1" : "Piedmont Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30308"
	},
	{
		"association_name" : "Defoors Mill Homeowners Association, Inc.",
		"assoc_code" : "576",
		"Address1" : "101 Defoors Mills Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30318"
	},
	{
		"association_name" : "Brickstone Heights Homeowners Association, Inc",
		"assoc_code" : "597",
		"Address1" : "101 Brickstone Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Woodcliff Condominium Association, Inc.",
		"assoc_code" : "840",
		"Address1" : "8150 Ison Rd NE",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30350"
	},
	{
		"association_name" : "The Vanderbilt Unit Owners Association Inc",
		"assoc_code" : "1085",
		"Address1" : "3071 Lenox Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Inman Village Townhome Owners Association, Inc",
		"assoc_code" : "465",
		"Address1" : "200 Montag Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Peachtree Orleans Condominium Assoc. Inc.",
		"assoc_code" : "727",
		"Address1" : "3675 Peachtree Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "2632 Peachtree Road Condominium Association Inc",
		"assoc_code" : "2041",
		"Address1" : "2632 Peachtree Road NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Danbury Parc Homeowners Association Inc.  9-30-23",
		"assoc_code" : "1427",
		"Address1" : "3602 Ashcroft Bend",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Le Chateau Condominium Association, Inc",
		"assoc_code" : "1638",
		"Address1" : "2865 Lenox Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Brookhaven Park Homeowners Association",
		"assoc_code" : "723",
		"Address1" : "1174 Brookhaven Park Place",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Vintage Square Homeowners Association Inc",
		"assoc_code" : "1960",
		"Address1" : "108 Ryan Way SE",
		"City" : "SMYRNA",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Cedar Grove Village Homeowners Association, Inc.",
		"assoc_code" : "1511",
		"Address1" : "Village Loop",
		"City" : "FAIRBURN",
		"State" : "GA",
		"Zip" : "30213"
	},
	{
		"association_name" : "Village Walk And Camden Village Hoa",
		"assoc_code" : "1721",
		"Address1" : "Village Park Drive",
		"City" : "NEWNAN",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "Meadow Wood Condominium Association Inc",
		"assoc_code" : "1067",
		"Address1" : "Lake Court",
		"City" : "CHAMBLEE",
		"State" : "GA",
		"Zip" : "30341"
	},
	{
		"association_name" : "Annelise Park Community Association Inc  3-31-23",
		"assoc_code" : "1940",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Villages At Lake Ridge Homeowners Association, Inc",
		"assoc_code" : "565",
		"Address1" : "Loch Forest Way",
		"City" : "RIVERDALE",
		"State" : "GA",
		"Zip" : "30296"
	},
	{
		"association_name" : "Villages At Bridlewood Community Association, Inc.",
		"assoc_code" : "592",
		"Address1" : "Horseshoe Bend",
		"City" : "Riverdale",
		"State" : "GA",
		"Zip" : "30274"
	},
	{
		"association_name" : "Park Place South Homeowners Association, Inc    10-31-2024",
		"assoc_code" : "513",
		"Address1" : "Park Pl S",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Avery Park Community Association Inc",
		"assoc_code" : "232",
		"Address1" : "10",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30263"
	},
	{
		"association_name" : "Gasket City Lofts Condominium Association, Inc",
		"assoc_code" : "560",
		"Address1" : "490 Marietta Street NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "908 Juniper Condominium Association Inc",
		"assoc_code" : "1865",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Olmsted Community Association Inc",
		"assoc_code" : "1564",
		"Address1" : "3 Ashville Court",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "Cobblestone Creek Community Association Inc  10-31-23",
		"assoc_code" : "1503",
		"Address1" : "5804 Cobblestone Creek Circle",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Gardens At Arbor Springs Homeowners Association Inc",
		"assoc_code" : "1939",
		"Address1" : "100 Arbor Springs Parkway",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "33 Ponce Condominium Association Inc  12-31-2022",
		"assoc_code" : "277",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Bentwater Homeowners Association, Inc.  7-31-25",
		"assoc_code" : "384",
		"Address1" : "Bentwater Court",
		"City" : "Acworth",
		"State" : "GA",
		"Zip" : "30101"
	},
	{
		"association_name" : "Chastain Place Homeowners Association Inc",
		"assoc_code" : "209",
		"Address1" : "Roswell Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Residences At Studioplex Condominium Association Inc",
		"assoc_code" : "1797",
		"Address1" : "661 Auburn Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "The Brownstones At Habersham Hoa, Inc.  6-30-23",
		"assoc_code" : "846",
		"Address1" : "3542 Roswell Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Central Park Lofts Condominium Association Inc  1-31-25",
		"assoc_code" : "1872",
		"Address1" : "395 Central Park Pl NE UNIT 54",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Park Place South Lofts Unit Owners Association Inc",
		"assoc_code" : "1331",
		"Address1" : "1752 Pryor Rd SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30315"
	},
	{
		"association_name" : "Manchester Community Association Inc",
		"assoc_code" : "1867",
		"Address1" : "2067 Telfair Court",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Studioplex Alley Master Condo Assn Inc",
		"assoc_code" : "1672",
		"Address1" : "661 Auburn Ave",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "351 Hill Neighborhood Association Inc - 09\/30\/22",
		"assoc_code" : "2100",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Village Of Dunwoody Homeowner Association",
		"assoc_code" : "864",
		"Address1" : "172 Peachtree Hollow Ct NE,",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Eastside Walk Community Association, Inc.  12-31-22",
		"assoc_code" : "2123",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Canterbury Park Homeowners Association, Inc.",
		"assoc_code" : "366",
		"Address1" : "LENOX ROAD NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "River District At Berkeley Lake Homeowners Association Inc",
		"assoc_code" : "1453",
		"Address1" : "Central River Park",
		"City" : "Berkeley Lake",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "McKays Mill Master Association, Inc",
		"assoc_code" : "1172",
		"Address1" : "Habersham Way",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37067"
	},
	{
		"association_name" : "Brookwood Forest Unit Owners Association, Inc",
		"assoc_code" : "627",
		"Address1" : "120 Alden Ave NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Walden Pond Coweta County Hoa Inc  4-30-23",
		"assoc_code" : "2081",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Newnan Lakes Business Center, Inc.",
		"assoc_code" : "1144",
		"Address1" : "Newnan Lakes Blvd\/",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30263"
	},
	{
		"association_name" : "Retreat On West Point Lake Assn Inc",
		"assoc_code" : "1805",
		"Address1" : "326 Retreat Trail",
		"City" : "LAGRANGE",
		"State" : "GA",
		"Zip" : "30240"
	},
	{
		"association_name" : "Piedmont Commons Condominium Association",
		"assoc_code" : "789",
		"Address1" : "2985 Piedmont Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "The Grandview Condominium Association Inc",
		"assoc_code" : "1512",
		"Address1" : "Lakeside Dr NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30326"
	},
	{
		"association_name" : "Siena At Renaissance Park Condominium Association",
		"assoc_code" : "1562",
		"Address1" : "RENAISSANCE PKWY NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30308"
	},
	{
		"association_name" : "200 La Peninsula Condominium Association Inc",
		"assoc_code" : "2219",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Augusta Court Condominium Association, Inc.  5-31-23",
		"assoc_code" : "2172",
		"Address1" : "Gage Lane",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34113"
	},
	{
		"association_name" : "Coon Key Pass Fishing Village Condominium Association, Inc.",
		"assoc_code" : "2175",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Cypress Gate Condominium Association, Inc.",
		"assoc_code" : "2177",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Fairways At Marco Shores Commons Association, Inc.",
		"assoc_code" : "2178",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Fairways I At Marco Shores Condominium Association, Inc.",
		"assoc_code" : "2179",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Fairways II at Marco Shores Condominium Association, Inc.  7-31-23",
		"assoc_code" : "2180",
		"Address1" : "Mainsail Drive",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34114"
	},
	{
		"association_name" : "Lakewood Condominium Association Iii, Inc.",
		"assoc_code" : "2183",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Lakewood Community Services Association, Inc.",
		"assoc_code" : "2184",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Lakewood Villas II Homeowners Association, Inc.",
		"assoc_code" : "2185",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Lakewood Villas IV Homeowners Association, Inc.",
		"assoc_code" : "2186",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Lakewood Villas VI Homeowners Association, Inc.",
		"assoc_code" : "2187",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Lakewood Villas VIII Homeowners Association, Inc.",
		"assoc_code" : "2188",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Montego Manor, Inc.  3-31-23",
		"assoc_code" : "2189",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "The Oldetowne Condominium Of Naples, Inc.  9-30-23",
		"assoc_code" : "2190",
		"Address1" : "7th Avenue South",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34102"
	},
	{
		"association_name" : "Pinewood Lakes Condominium I Inc",
		"assoc_code" : "2220",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Riviera Club Condominium Association Of Naples, Inc.  3-31-25",
		"assoc_code" : "2192",
		"Address1" : "Binnacle Drive",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34103"
	},
	{
		"association_name" : "Royal Palm Apartments, Inc.",
		"assoc_code" : "2194",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Sandpiper Cove, Inc.",
		"assoc_code" : "2195",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Sea Pines At Bay Forest Condominium Association, Inc.  8-31-23",
		"assoc_code" : "2196",
		"Address1" : "Wimborne Lane",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34104"
	},
	{
		"association_name" : "The St Charles Condominium Of Naples, Inc.  10-31-23",
		"assoc_code" : "2197",
		"Address1" : "10th Ave South",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34102"
	},
	{
		"association_name" : "The Suzanne Condominium Association, Inc.",
		"assoc_code" : "2198",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Steeplechase Of Naples Condominium Associations, Inc.  1-31-23",
		"assoc_code" : "2199",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Tropic Schooner Condominium Apartments Of Marco, Inc.  7-31-23",
		"assoc_code" : "2200",
		"Address1" : "Mainsail Drive",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34114"
	},
	{
		"association_name" : "Vista Gardens Of Naples Condominium Association, Inc.  10-31-23",
		"assoc_code" : "2202",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Wedgmont, Inc.  3-31-25",
		"assoc_code" : "2204",
		"Address1" : "Palm View Drive",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34110"
	},
	{
		"association_name" : "Alston Place Townhome Association Inc",
		"assoc_code" : "1971",
		"Address1" : "Lenox Road NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Paces Battle Homeowners Association, Inc.",
		"assoc_code" : "585",
		"Address1" : "Paces Battle Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Old Paces Place Community Association, Inc.",
		"assoc_code" : "638",
		"Address1" : "Old Paces Pl NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "3649 Peachtree Road Association, Inc",
		"assoc_code" : "503",
		"Address1" : "Peachtree Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "3655 Peachtree Condominium Association, Inc.",
		"assoc_code" : "380",
		"Address1" : "3655 Peachtree Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Parkside At Lindbergh Homeowners Association, Inc.",
		"assoc_code" : "582",
		"Address1" : "Lindbergh Dr NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Village Row Homeowner Association, Inc.",
		"assoc_code" : "333",
		"Address1" : "3003 Ranch Rd SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "River Oaks Condominium Association, Inc.",
		"assoc_code" : "538",
		"Address1" : "5632 River Oaks Place",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Summit At West Ridge Homeowners Association Inc",
		"assoc_code" : "1859",
		"Address1" : "Nobility Wy",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Mason Flats Condominium Association",
		"assoc_code" : "2061",
		"Address1" : "Mason Drive",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Howell Mill Plantation Condo Association, Inc",
		"assoc_code" : "518",
		"Address1" : "Howell Mill Plantation",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Village At Grant Park Unit Owners Assoc., Inc.",
		"assoc_code" : "813",
		"Address1" : "Grant Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30315"
	},
	{
		"association_name" : "Old Vinings Mill Homeowners Association Inc",
		"assoc_code" : "1261",
		"Address1" : "Vinings Mill Walk",
		"City" : "SMYRNA",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Foxland Park Villa Association",
		"assoc_code" : "1676",
		"Address1" : "Albatross Way",
		"City" : "Gallatin",
		"State" : "TN",
		"Zip" : "37066"
	},
	{
		"association_name" : "Old Hickory Crossing Homeowners Association Llc",
		"assoc_code" : "2151",
		"Address1" : "Legacy Drive",
		"City" : "Antioch",
		"State" : "TN",
		"Zip" : "37013"
	},
	{
		"association_name" : "Lanier Park Homeowners Association, Inc.",
		"assoc_code" : "1139",
		"Address1" : "Franco Rd",
		"City" : "Madison",
		"State" : "TN",
		"Zip" : "37115"
	},
	{
		"association_name" : "Seven Springs Estates Homeowners Association, Inc.",
		"assoc_code" : "1140",
		"Address1" : "Seven Springs Drive",
		"City" : "Mount Juliet",
		"State" : "TN",
		"Zip" : "37122"
	},
	{
		"association_name" : "Nashville Mill Run Homeowners Association, Inc.",
		"assoc_code" : "1200",
		"Address1" : "Claybrook Lane",
		"City" : "Cane Ridge",
		"State" : "TN",
		"Zip" : "37013"
	},
	{
		"association_name" : "Prescott Place Homeowners Association, Inc",
		"assoc_code" : "1220",
		"Address1" : "Anston Park",
		"City" : "Franklin",
		"State" : "TN",
		"Zip" : "37069"
	},
	{
		"association_name" : "Trent Park Homeowners Association Inc.",
		"assoc_code" : "1327",
		"Address1" : "Walesworth Drive",
		"City" : "Franklin",
		"State" : "TN",
		"Zip" : "37069"
	},
	{
		"association_name" : "Mt View Subdivision Homeowners Association Inc",
		"assoc_code" : "1448",
		"Address1" : "Mt View Ridge Drive",
		"City" : "Cane Ridge",
		"State" : "TN",
		"Zip" : "37013"
	},
	{
		"association_name" : "Hermitage Springs Estates Homeowners Association Inc  2-29-24",
		"assoc_code" : "1592",
		"Address1" : "5008 Southfork Blvd",
		"City" : "Old Hickory",
		"State" : "TN",
		"Zip" : "37138"
	},
	{
		"association_name" : "Tap Root Hills Homeowners Association Inc",
		"assoc_code" : "1606",
		"Address1" : "Nolencrest Drive",
		"City" : "Franklin",
		"State" : "TN",
		"Zip" : "37067"
	},
	{
		"association_name" : "Woods At Monticello Homeowners Association, Inc.",
		"assoc_code" : "1772",
		"Address1" : "Monticello Street",
		"City" : "Nashville",
		"State" : "TN",
		"Zip" : "37207"
	},
	{
		"association_name" : "Ridenour Townhome Association Two Inc",
		"assoc_code" : "1405",
		"Address1" : "1701 Oakbrook Ln NW",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30152"
	},
	{
		"association_name" : "Preserve At Woodland Creek Townhome Association, Inc",
		"assoc_code" : "451",
		"Address1" : "147 Finsbury Lane",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Pinnacle Place & Victoria Gardens Neighborhood Assn, Inc.",
		"assoc_code" : "2161",
		"Address1" : "River Green Avenue",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "Riverstone Commons Homeowners Association, Inc.",
		"assoc_code" : "1158",
		"Address1" : "100 Riverstone Commons Circle",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "Wildbrooke Community Association Inc.",
		"assoc_code" : "2017",
		"Address1" : "2000 Seven Hills Connector",
		"City" : "Acworth",
		"State" : "GA",
		"Zip" : "30101"
	},
	{
		"association_name" : "Homeowners Association Of Palisades Inc",
		"assoc_code" : "2082",
		"Address1" : "327 Palisades Pkwy",
		"City" : "Dallas",
		"State" : "GA",
		"Zip" : "30157"
	},
	{
		"association_name" : "Legacy At The River Line Townhome Association Inc.",
		"assoc_code" : "1818",
		"Address1" : "Century Park Place",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Brownstone Square Condominium Association Inc",
		"assoc_code" : "2038",
		"Address1" : "Southlake Parkway",
		"City" : "Hoover",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Nesbit Lakes Homeowners Association, Inc.",
		"assoc_code" : "884",
		"Address1" : "200 Courtyard Place",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Richmond Glen Homeowners Association Inc  12-31-2022",
		"assoc_code" : "1888",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Crabapple Crossing Owners Association Inc",
		"assoc_code" : "2223",
		"Address1" : "Dorsland Way and Broadwell Rd",
		"City" : "Milton",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Vickery Lake Homeowners Association, Inc  12-31-23",
		"assoc_code" : "1022",
		"Address1" : "6520 Vickery Post Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Leeward Walk Swim And Tennis Club Inc",
		"assoc_code" : "1312",
		"Address1" : "100 Leeward Run Ct",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "215 Arizona Townhome Association",
		"assoc_code" : "1776",
		"Address1" : "195 Arizona Ave NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Weatherstone Property Owners Association Inc",
		"assoc_code" : "2086",
		"Address1" : "372 Weatherstone Place",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Haynes Manor Property Owners Association, Inc.",
		"assoc_code" : "850",
		"Address1" : "3090 Haynes Trail",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Westbury Park Community Homeowners Association Inc",
		"assoc_code" : "1808",
		"Address1" : "3390 Peachtree Rd NE Suite 100",
		"City" : "Conyers",
		"State" : "GA",
		"Zip" : "30326"
	},
	{
		"association_name" : "The Retreat At Bon Secour Owners Association Inc  8-31-23",
		"assoc_code" : "2236",
		"Address1" : "Bienville Ave.",
		"City" : "Gulf Shores",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Primland Owners Association Inc  4-30-24",
		"assoc_code" : "2278",
		"Address1" : "Bronze Ln",
		"City" : "Foley",
		"State" : "AL",
		"Zip" : "36535"
	},
	{
		"association_name" : "Villas At St Charles Property Owners Association Inc  5-31-24",
		"assoc_code" : "2304",
		"Address1" : "25806 Pollard Rd",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : "36526"
	},
	{
		"association_name" : "Huntington Woods Homeowners Association Inc",
		"assoc_code" : "2266",
		"Address1" : "304 Blackfriars St",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Rosewood Owners Association Inc",
		"assoc_code" : "2284",
		"Address1" : "Caper Ave",
		"City" : "Foley",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Paces West Homeowners Association, Inc.",
		"assoc_code" : "507",
		"Address1" : "1 Paces West Terrace NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Creekside At Vinings Homeowners Association Inc",
		"assoc_code" : "1573",
		"Address1" : "1342 Creekside Pl SE",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30082"
	},
	{
		"association_name" : "2000 Paces Ferry Homeowners Association, Inc",
		"assoc_code" : "564",
		"Address1" : "1805 Paces Ferry Court",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "The Palms Condominium Association, Inc.  7-31-23",
		"assoc_code" : "383",
		"Address1" : "Rondak Circle",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Carlyle Park Homeowners Association, Inc.",
		"assoc_code" : "346",
		"Address1" : "Carlyle Park Drive NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Grantham Park Homeowners Association, Inc.",
		"assoc_code" : "1746",
		"Address1" : "8295 GA-92",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30189"
	},
	{
		"association_name" : "ALHOA, Inc., dba Autumn Lake HOA  4-30-23",
		"assoc_code" : "1786",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Madison Falls HOA",
		"assoc_code" : "1388",
		"Address1" : "103 Bevington Ln",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Winfield Homeowners Association, Inc.   9-30-24",
		"assoc_code" : "1554",
		"Address1" : "4550 TRANQUIL FIELD COURT",
		"City" : "Acworth",
		"State" : "GA",
		"Zip" : "30102"
	},
	{
		"association_name" : "Stillwater Property Owners Association, Inc.  6-30-23",
		"assoc_code" : "1647",
		"Address1" : "Stillwater Park Ct.",
		"City" : "Marietta,",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "Kennesaw Battle Condominium Association Inc",
		"assoc_code" : "1640",
		"Address1" : "1614 Perserverence Hill Circle",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30152"
	},
	{
		"association_name" : "Morton Chase Homeowners Association, Inc.",
		"assoc_code" : "1543",
		"Address1" : "205 Morton Creek Circle",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "The Estates Homeowners Association, Inc.",
		"assoc_code" : "1545",
		"Address1" : "15 Creekside Ct",
		"City" : "Acworth",
		"State" : "GA",
		"Zip" : "30101"
	},
	{
		"association_name" : "Dresden Square Homeowners Association, Inc.  10-31-23",
		"assoc_code" : "1536",
		"Address1" : "2840 Dresden Square Dr.",
		"City" : "Chamblee",
		"State" : "GA",
		"Zip" : "30341-5100"
	},
	{
		"association_name" : "Heritage Club Homeowners Association, Inc.",
		"assoc_code" : "1537",
		"Address1" : "3200 Citation Ave NW",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30144"
	},
	{
		"association_name" : "Richmond Green Condominium Association, Inc. 10-31-2022",
		"assoc_code" : "1551",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Habersham Oaks Condominium Association, Inc",
		"assoc_code" : "1556",
		"Address1" : "3636 Habersham Rd NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Wynnes Ridge Condominium Association, Inc.",
		"assoc_code" : "347",
		"Address1" : "Wynnes Ridge Circle",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30067"
	},
	{
		"association_name" : "55 Delmont Condominium Association, Inc.",
		"assoc_code" : "570",
		"Address1" : "Delmont Dr NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Briarcliff Commons Community Association Inc.  2-29-24",
		"assoc_code" : "839",
		"Address1" : "Briarcliff Commons",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30345"
	},
	{
		"association_name" : "Crestwood Condo Owners Association Inc",
		"assoc_code" : "2015",
		"Address1" : "Peachtree Rd NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Villa At Buckhead Heights Condominium Association, Inc",
		"assoc_code" : "734",
		"Address1" : "Kingsboro Road NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30326"
	},
	{
		"association_name" : "The Giant Lofts Condominium Association, Inc.",
		"assoc_code" : "1132",
		"Address1" : "Marietta St NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Emerald Lake Condominium Association Inc.",
		"assoc_code" : "2120",
		"Address1" : "Foxhall Lane",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "3660 Peachtree Road Condominium Association Inc  4-30-23",
		"assoc_code" : "210",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Greys Landing Townhome Association Inc",
		"assoc_code" : "2044",
		"Address1" : "Sandtown Rd SW",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30008"
	},
	{
		"association_name" : "The Cottages Of Roswell Owners Association Inc  5-31-23",
		"assoc_code" : "1472",
		"Address1" : "Victoria Way",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Caswell Overlook Community Association Inc",
		"assoc_code" : "1458",
		"Address1" : "Caswell Pkwy",
		"City" : "MARIETTA",
		"State" : "GA",
		"Zip" : "30060"
	},
	{
		"association_name" : "The Gables On Peachtree Homeowners Association Inc",
		"assoc_code" : "777",
		"Address1" : "Peachtree Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Grove Park Unit Owners Association, Inc.",
		"assoc_code" : "1377",
		"Address1" : "Grove Field Ln",
		"City" : "MARIETTA",
		"State" : "GA",
		"Zip" : "30064"
	},
	{
		"association_name" : "Roxboro Walk Homeowners Association Inc",
		"assoc_code" : "1513",
		"Address1" : "Roxboro Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30326"
	},
	{
		"association_name" : "Parc Saint James Homeowners Association Inc",
		"assoc_code" : "1678",
		"Address1" : "61 Chemin De Vie",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Piedmont And Third Condominium",
		"assoc_code" : "408",
		"Address1" : "155 3rd St NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30308"
	},
	{
		"association_name" : "Inman Motor Works Condominium Association, Inc.",
		"assoc_code" : "852",
		"Address1" : "DeKalb Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Glen Iris Lofts Condominium Association, Inc.",
		"assoc_code" : "814",
		"Address1" : "Glen Iris Dr NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30308"
	},
	{
		"association_name" : "Glenridge Creek Homeowners Association, Inc.",
		"assoc_code" : "883",
		"Address1" : "Glenridge Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "The Creek At Arthur Hills Homeowners Association Inc",
		"assoc_code" : "1417",
		"Address1" : "Creekwater Overlook",
		"City" : "ACWORTH",
		"State" : "GA",
		"Zip" : "30101"
	},
	{
		"association_name" : "Carlyle Ridge Condominium Unit Owners Association",
		"assoc_code" : "413",
		"Address1" : "GLENRIDGE DR",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Glen Abbey Homeowners Association, Inc.",
		"assoc_code" : "986",
		"Address1" : "Grey Abbey Drive",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Peachtree Place Homeowners Association Inc",
		"assoc_code" : "1169",
		"Address1" : "660 Courageous Ct",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30043"
	},
	{
		"association_name" : "Kempston Place Homeowners Association Inc  12-31-2022",
		"assoc_code" : "2150",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Westoak Community Association Inc  4-30-23",
		"assoc_code" : "2040",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Executive Park Condominium Association Inc",
		"assoc_code" : "235",
		"Address1" : "1600 Executive Park Lane NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30329"
	},
	{
		"association_name" : "Plaza Towers Condominium Association Inc",
		"assoc_code" : "2164",
		"Address1" : "Peachtree Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "The Concorde Condominium Association",
		"assoc_code" : "1108",
		"Address1" : "Pharr Ct S",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Lakeshore Homeowners Association, Inc",
		"assoc_code" : "1600",
		"Address1" : "101 Lakeshore  Parkway",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30263"
	},
	{
		"association_name" : "The Cottages At Indian Park Homeowners Association Inc.  5-31-25",
		"assoc_code" : "2106",
		"Address1" : "COMANCHE WAY",
		"City" : "MURFREESBORO",
		"State" : "TN",
		"Zip" : "37128"
	},
	{
		"association_name" : "Renaissance Park Condominium Association Inc",
		"assoc_code" : "1256",
		"Address1" : "Gilbert Trail",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30308"
	},
	{
		"association_name" : "Chastain Walk Condominium Association, Inc.",
		"assoc_code" : "1542",
		"Address1" : "Chastain Walk,",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Morningside Place Homeowners Association Inc",
		"assoc_code" : "265",
		"Address1" : "Morningside Place",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Gramercy Condominium Association, Inc",
		"assoc_code" : "1334",
		"Address1" : "Holly Avenue",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30338"
	},
	{
		"association_name" : "West Wieuca Oaks Condominium Association Inc",
		"assoc_code" : "1873",
		"Address1" : "300 W Wieuca Rd, NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Wieuca Overlook Homeowners Association, Inc  12-31-23",
		"assoc_code" : "526",
		"Address1" : "4216 Wieuca Overlook NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Valley Brook Owners Association, Inc.",
		"assoc_code" : "1390",
		"Address1" : "330 Valley Brook Way",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Glenwood Green Condominium Association, Inc.",
		"assoc_code" : "699",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Park At East Paces Townhomes Owners Association, Inc",
		"assoc_code" : "1080",
		"Address1" : "Roxboro Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Heritage Oaks Condominium Association, Inc.   12-31-24",
		"assoc_code" : "1143",
		"Address1" : "100 Bainbridge Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Park At East Paces Master Condominium Association",
		"assoc_code" : "1088",
		"Address1" : "East Paces Way",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30326"
	},
	{
		"association_name" : "DO NOT USE The Ashford Condominium Association Inc. 11-30-2022",
		"assoc_code" : "1338",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Norgate Manor Condominium Association Inc",
		"assoc_code" : "207",
		"Address1" : "Lawrenceville Highway",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30033"
	},
	{
		"association_name" : "Sutton Park Homeowners Association, Inc.",
		"assoc_code" : "1591",
		"Address1" : "LONGMOOR LANE",
		"City" : "SMYRNA",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Woodrush Court Hoa",
		"assoc_code" : "1378",
		"Address1" : "Goldfinch Circle",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "Regency At Oakdale Ridge Townhome Association, Inc.",
		"assoc_code" : "1211",
		"Address1" : "Evadale Ct",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "The Wilsonian Condominium Association Inc.",
		"assoc_code" : "1317",
		"Address1" : "Myrtle St NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30308"
	},
	{
		"association_name" : "Walden On Lenox Condominium Association Inc",
		"assoc_code" : "1277",
		"Address1" : "Brittany Way",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Village At Williams Park Homeowners Association Inc",
		"assoc_code" : "2088",
		"Address1" : "Mathews St SE",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Lenox Pointe Owners Association Inc  3-31-23",
		"assoc_code" : "1858",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Bridle Creek Community Association Inc  7-31-23",
		"assoc_code" : "2162",
		"Address1" : "129 Weymouth Drive",
		"City" : "Locust Grove",
		"State" : "GA",
		"Zip" : "30248"
	},
	{
		"association_name" : "North Ridge Condominium Association Inc",
		"assoc_code" : "1681",
		"Address1" : "2000 Clayton State Blvd",
		"City" : "Morrow",
		"State" : "GA",
		"Zip" : "30260"
	},
	{
		"association_name" : "Avian Forest Homeowners Association Inc  5-31-23",
		"assoc_code" : "2031",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "SWHOA Inc",
		"assoc_code" : "2085",
		"Address1" : "1574 Buffington Way",
		"City" : "Griffin",
		"State" : "GA",
		"Zip" : "30224"
	},
	{
		"association_name" : "River Crest Neighborhood Association Inc  5-12-23",
		"assoc_code" : "1996",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Georgian Manor Condominium Association  5-31-24",
		"assoc_code" : "531",
		"Address1" : "3648 Peachtree Road NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Windsor Estates Community Association Inc 10-31-2022",
		"assoc_code" : "1868",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Hedges Park Homeowners Association Inc.  5-31-23",
		"assoc_code" : "1806",
		"Address1" : "Hedges St SE",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30008"
	},
	{
		"association_name" : "Mount Vernon Plantation Community Association, Inc.",
		"assoc_code" : "1657",
		"Address1" : "Mount Vernon Hwy.",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Orchards Of Big Creek Condominium Association Inc  10-31-23",
		"assoc_code" : "1977",
		"Address1" : "Wren Hollow Ct.",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Wembley Hall Homeowners Association, Inc. - 09\/30\/2022",
		"assoc_code" : "965",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Country Hills Estates Homeowners Association Inc",
		"assoc_code" : "2124",
		"Address1" : "510 Belada Blvd",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Townhomes At Sandy Springs Condominium Association",
		"assoc_code" : "1555",
		"Address1" : "Roswell Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Savoy At Town Brookhaven Townhome Association Inc",
		"assoc_code" : "1834",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Park Regency Condominium Association Inc  12-31-22",
		"assoc_code" : "2136",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Winnipeg Place Homeowner Association",
		"assoc_code" : "1882",
		"Address1" : "Toronto Road, North",
		"City" : "North Augusta",
		"State" : "SC",
		"Zip" : "29841"
	},
	{
		"association_name" : "Berkley Hills Neighborhood Association, Inc.  11-30-23",
		"assoc_code" : "1804",
		"Address1" : "Berkley Hills Pass",
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : "30809"
	},
	{
		"association_name" : "Rhodes Farm Property Owners Association Inc  9-30-23",
		"assoc_code" : "2168",
		"Address1" : "Rhodes Trail",
		"City" : "Martinez",
		"State" : "GA",
		"Zip" : "30907"
	},
	{
		"association_name" : "Royal Oak Community Association Inc",
		"assoc_code" : "2207",
		"Address1" : "Linsmore Ave",
		"City" : "Grovetown",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Enclave Lake Oconee Homeowners Association, Inc.",
		"assoc_code" : "1785",
		"Address1" : "Collis Marina Rd NE, Eatonton",
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : "31024"
	},
	{
		"association_name" : "Greenpoint Property Owners Association Inc",
		"assoc_code" : "1944",
		"Address1" : "Appling Harlem Rd",
		"City" : "Harlem",
		"State" : "GA",
		"Zip" : "30814"
	},
	{
		"association_name" : "Wilshire Estates Community Association Inc",
		"assoc_code" : "1006",
		"Address1" : "101 Holly Springs Drive",
		"City" : "Peachtree City",
		"State" : "GA",
		"Zip" : "30269"
	},
	{
		"association_name" : "100 Rumson Community Association Inc.",
		"assoc_code" : "1793",
		"Address1" : "100 Rumson Court",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Camp Creek Point Homeowners Association",
		"assoc_code" : "1896",
		"Address1" : "Camp Creek Point Drive,",
		"City" : "Panama City Beach",
		"State" : "FL",
		"Zip" : "32461"
	},
	{
		"association_name" : "Cassine Station Owners Association",
		"assoc_code" : "1897",
		"Address1" : "Cassine Way",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Estuary Owners Association   6-30-24",
		"assoc_code" : "1901",
		"Address1" : "Nicole Forest Drive",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Forest Lakes Community Owners Association",
		"assoc_code" : "1902",
		"Address1" : "West County Hwy 30A",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Melodia Subdivision Homeowners Association Inc",
		"assoc_code" : "1915",
		"Address1" : "Melodia Lane",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Summers Edge Homeowners Association Inc  5-31-25",
		"assoc_code" : "1920",
		"Address1" : "Ryan St.,",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Heritage Place Unit Owners Association Inc",
		"assoc_code" : "1444",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Dynamic Metals Lofts Condominium Association, Inc",
		"assoc_code" : "826",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Melrose Park Condominium Assoc.",
		"assoc_code" : "751",
		"Address1" : "3rd Street",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30308"
	},
	{
		"association_name" : "Park At Poplar Creek Hoa Inc",
		"assoc_code" : "769",
		"Address1" : "Goodwood Blvd SE",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Glenleigh Homeowner Association Inc.  2-28-2023",
		"assoc_code" : "2166",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Wetherbrooke Townhome, Inc",
		"assoc_code" : "256",
		"Address1" : "201 Aldridge Place",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30082"
	},
	{
		"association_name" : "Park At Vinings Homeowners Association, Inc.",
		"assoc_code" : "957",
		"Address1" : "2504 Alvecot Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Sterling Crossville Townhomes Unit Owners Association Inc",
		"assoc_code" : "1893",
		"Address1" : "Sterling Way",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Devonshire Court Homeowners Association Inc",
		"assoc_code" : "242",
		"Address1" : "Belridge Ct",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Cove At Vinings Estates Townhomes Association Inc   6-30-24",
		"assoc_code" : "276",
		"Address1" : "4700 Legacy Cove Lane",
		"City" : "MABLETON",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Vinings Parc East Townhomes Association Inc  5-31-24",
		"assoc_code" : "1828",
		"Address1" : "Nobility Wy",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Carriage Hill Homeowner Association Inc",
		"assoc_code" : "2155",
		"Address1" : "5254 Kershaw Ct SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Lake Redwine Plantation Homeowners Association, Inc.",
		"assoc_code" : "1447",
		"Address1" : "HIGH GARDEN TERRACE",
		"City" : "NEWNAN",
		"State" : "GA",
		"Zip" : "30263"
	},
	{
		"association_name" : "Reynolds Ridge Owners Association",
		"assoc_code" : "1595",
		"Address1" : "Old Berzelia Road",
		"City" : "Grovetown",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Canton Park Community Association Inc",
		"assoc_code" : "1864",
		"Address1" : "Riverwatch Parkway",
		"City" : "Evans",
		"State" : "GA",
		"Zip" : "30809"
	},
	{
		"association_name" : "Canterbury Farms Association, Inc.",
		"assoc_code" : "1362",
		"Address1" : "Canterbury Farms Pkwy",
		"City" : "Grovetown",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Aberdeen Association Inc",
		"assoc_code" : "1586",
		"Address1" : "Aberdeen Circle",
		"City" : "Grovetown",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Harris Ridge Homeowners Association Inc",
		"assoc_code" : "1622",
		"Address1" : "Wrightsboro Road",
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Jessica Creek Property Association, Inc.  3-31-23",
		"assoc_code" : "1367",
		"Address1" : None,
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Hammonds Ferry Neighborhood Association, Inc  2-29-24",
		"assoc_code" : "1419",
		"Address1" : "Crystal Lake Drive",
		"City" : "North Augusta",
		"State" : "GA",
		"Zip" : "29841"
	},
	{
		"association_name" : "Liberty Hill Community Association Inc.",
		"assoc_code" : "1642",
		"Address1" : "Monroe Street",
		"City" : "Grovetown",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Reserve Association Inc  2-28-25",
		"assoc_code" : "1217",
		"Address1" : "Founders Lane",
		"City" : "Evans",
		"State" : "GA",
		"Zip" : "30809"
	},
	{
		"association_name" : "Riverwood Plantation Association Inc.",
		"assoc_code" : "1219",
		"Address1" : "Riverwood Parkway",
		"City" : "Evans",
		"State" : "GA",
		"Zip" : "30809"
	},
	{
		"association_name" : "Riverwood Swimming Pool LLC",
		"assoc_code" : "1226",
		"Address1" : "Sandleton Way",
		"City" : "Evans",
		"State" : "GA",
		"Zip" : "30809"
	},
	{
		"association_name" : "Bridgemill Community Association, Inc",
		"assoc_code" : "1970",
		"Address1" : "Village Professional Drive Suite 310",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "River Glen HOA (1), Inc.",
		"assoc_code" : "670",
		"Address1" : "3630 River Ferry Drive",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Dominion Walk Community Association, Inc.",
		"assoc_code" : "869",
		"Address1" : "939 Dominion Walk Dr SW",
		"City" : "Snellville",
		"State" : "GA",
		"Zip" : "30078"
	},
	{
		"association_name" : "Jefferson Township Owners Association, Inc.  9-30-24",
		"assoc_code" : "1550",
		"Address1" : "4631 Jefferson Township Ln",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "Abbotts View Homeowners Association, Inc.  11-30-23",
		"assoc_code" : "958",
		"Address1" : "610 Abbotsts View Ct",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Reynolds Walk Condominium Association, Inc.",
		"assoc_code" : "932",
		"Address1" : "3600 Elkhorn Ct NW",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "Johnson Creek Homeowners Association, Inc.",
		"assoc_code" : "369",
		"Address1" : "34 High Top Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Creekside At Kimball Bridge Homeowners Association",
		"assoc_code" : "1737",
		"Address1" : "4624 Fountain Bleau Ct",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Crawford Oaks Homeowners Association, Inc",
		"assoc_code" : "1019",
		"Address1" : "5206 Birch Court",
		"City" : "Oakwood",
		"State" : "GA",
		"Zip" : "30566"
	},
	{
		"association_name" : "Fowler Mill Community Association Inc",
		"assoc_code" : "1064",
		"Address1" : "260 Fowler Springs Ct",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Portland Row Community Association Inc  5-31-23",
		"assoc_code" : "2073",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "White Oaks Community Association Inc",
		"assoc_code" : "2098",
		"Address1" : "Booth Road SW and Bannon Way",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Villas At River Park Homeowners Association Inc",
		"assoc_code" : "2099",
		"Address1" : None,
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Heritage Point Neighborhood Association Inc",
		"assoc_code" : "2108",
		"Address1" : "Amsterdam Way",
		"City" : "Hampton",
		"State" : "GA",
		"Zip" : "30228"
	},
	{
		"association_name" : "Whispering Woods Community Association, Inc.",
		"assoc_code" : "2116",
		"Address1" : "7603 McGinnis Ferry Road",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Richmond Row Townhome Association Inc",
		"assoc_code" : "2122",
		"Address1" : "Lawrenceville-Suwanee Rd",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Edison Park Nashville Owners Association Inc.",
		"assoc_code" : "2049",
		"Address1" : "California Ave,",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37209"
	},
	{
		"association_name" : "Beau Chene Property Owners Association Inc  5-31-23",
		"assoc_code" : "2232",
		"Address1" : "Johns Creeks Commons",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Jubilee Farms Owners Association Inc  2-29-24",
		"assoc_code" : "2267",
		"Address1" : "Secretariat Blvd.",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Waterford Subdivision Property Owners Association Inc",
		"assoc_code" : "2307",
		"Address1" : "Austin Road",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Regents Park Community Association Inc",
		"assoc_code" : "1441",
		"Address1" : "Peachtree Rd",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "335 West Ponce Condominium Association",
		"assoc_code" : "1035",
		"Address1" : "West Ponce de Leon Avenue",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Weatherstone Condominium Association, Inc.",
		"assoc_code" : "967",
		"Address1" : "Weatherstone Dr NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Providence Townhomes Association, Inc.",
		"assoc_code" : "1151",
		"Address1" : "Providence Pl",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30033"
	},
	{
		"association_name" : "Durand Mill Community Association, Inc   12-31-24",
		"assoc_code" : "1041",
		"Address1" : "Durand Mill Drive",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Cove At Grant Park Homeowners Association",
		"assoc_code" : "1135",
		"Address1" : "Grant Cove Pl SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30315"
	},
	{
		"association_name" : "Inman Station Homeowners Association, Inc",
		"assoc_code" : "472",
		"Address1" : "DeKalb Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "East Lake Commons Homeowners Association Inc",
		"assoc_code" : "285",
		"Address1" : "Dancing Fox Rd",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30032"
	},
	{
		"association_name" : "Village View Condominium Association",
		"assoc_code" : "1173",
		"Address1" : "Olympic Place",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Village At Deaton Creek By Del Web Homeowners Association, Inc, The",
		"assoc_code" : "1810",
		"Address1" : "Deaton Creek Parkway",
		"City" : "Hoschton",
		"State" : "GA",
		"Zip" : "30548"
	},
	{
		"association_name" : "Thornhill Homeowners Association Inc",
		"assoc_code" : "1347",
		"Address1" : "Armistead Ct.",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Silver Leaf Community Association Inc.",
		"assoc_code" : "1373",
		"Address1" : "5305 Belle Ln",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Saddlebrook Community Association Inc.  10-31-23",
		"assoc_code" : "1329",
		"Address1" : "1425 Horseshoe Creek Ln,",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Brookhaven Lakes Homeowners Association, Inc.",
		"assoc_code" : "833",
		"Address1" : "170 Trimble Crest Drive",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Old Peachtree Crossing Homeowners Association Inc",
		"assoc_code" : "1078",
		"Address1" : "2861 Peachbrook Lane",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30043"
	},
	{
		"association_name" : "Retreat At Bay Creek Community Association Inc",
		"assoc_code" : "2024",
		"Address1" : "Golden Isles Drive and Bay Creek Road",
		"City" : "Loganville",
		"State" : "GA",
		"Zip" : "30052"
	},
	{
		"association_name" : "Hamilton Preserve Homeowners Association Inc",
		"assoc_code" : "1973",
		"Address1" : "4278 Braselton Hwy",
		"City" : "Hoschton",
		"State" : "GA",
		"Zip" : "30545"
	},
	{
		"association_name" : "Ivy Mill Plantation Homeowners Association",
		"assoc_code" : "1279",
		"Address1" : "Berry Ridge Court",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "La Vista Condominum Association Inc",
		"assoc_code" : "1961",
		"Address1" : "2950 Lavista Way",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30033"
	},
	{
		"association_name" : "Dillards Crossing Townhome Association, Inc.",
		"assoc_code" : "992",
		"Address1" : "2091 Dillard Crossing",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Brentwood Estates Homeowners Association Inc",
		"assoc_code" : "228",
		"Address1" : "Potomac View Ct",
		"City" : "Grayson",
		"State" : "GA",
		"Zip" : "30017"
	},
	{
		"association_name" : "Crestwood Township Homeowners Association Inc",
		"assoc_code" : "253",
		"Address1" : "10 Fern Crest Dr",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30045"
	},
	{
		"association_name" : "Idlewood Parc Community Association Inc",
		"assoc_code" : "2111",
		"Address1" : "425 Idlewood Parc Court",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Castle Pointe Hillside Commons Homeowners Association Inc  11-30-23",
		"assoc_code" : "1428",
		"Address1" : "910 Hillside Mill Drive",
		"City" : "Grayson",
		"State" : "GA",
		"Zip" : "30017"
	},
	{
		"association_name" : "Abacos Condominium Owners Association Inc",
		"assoc_code" : "1895",
		"Address1" : "W Co Hwy 30A",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Costa Blanca Condominium Association",
		"assoc_code" : "1898",
		"Address1" : "W Co. HWY 30A",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Gulf Place Caribbean Owners Association",
		"assoc_code" : "1906",
		"Address1" : "Spires Lane",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Villas At Santa Rosa Beach Owners Association Inc",
		"assoc_code" : "1924",
		"Address1" : "W County Highway 30A",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Gulf Place Residences Owners Association, Inc.",
		"assoc_code" : "2065",
		"Address1" : "Andrews Dr E",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Fieldstone Farms Homeowners Association, Inc",
		"assoc_code" : "1050",
		"Address1" : "Lexington Parkway",
		"City" : "Franklin",
		"State" : "TN",
		"Zip" : "37069"
	},
	{
		"association_name" : "Stoneledge Community HOA Inc",
		"assoc_code" : "2316",
		"Address1" : "Stoneledge Rd",
		"City" : "Jasper",
		"State" : "GA",
		"Zip" : "30143"
	},
	{
		"association_name" : "Foxboro Homeowners Association, Inc.",
		"assoc_code" : "1296",
		"Address1" : "foxboro lane",
		"City" : "Atlanta, GA",
		"State" : "GA",
		"Zip" : "30360"
	},
	{
		"association_name" : "Colony Park Citihomes I Condominium Association Inc",
		"assoc_code" : "1408",
		"Address1" : "209 14th St NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Colony Park Citihomes II",
		"assoc_code" : "1409",
		"Address1" : "244 13th Street NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Preserve At Agricultural Village Assn",
		"assoc_code" : "1770",
		"Address1" : "South Perry Parkway",
		"City" : "Perry",
		"State" : "GA",
		"Zip" : "31069"
	},
	{
		"association_name" : "River West Condominium Association Inc.",
		"assoc_code" : "2042",
		"Address1" : "NORTHSIDE PARKWAY",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Morningview Homeowners Association",
		"assoc_code" : "782",
		"Address1" : "Westbrook Rd",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Piccadilly Place Condominium Association, Inc.",
		"assoc_code" : "1752",
		"Address1" : "Graves Road",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30093"
	},
	{
		"association_name" : "Breckinridge Station Community Association Inc",
		"assoc_code" : "1482",
		"Address1" : "Briaroak Drive",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "The Cloisters Condominium Association Inc",
		"assoc_code" : "2063",
		"Address1" : "5250 Chemin De Vie Rd",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Loch Highland Homeowners Association, Inc.",
		"assoc_code" : "2126",
		"Address1" : "4242 Loch Highland Pass NE",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Round Hill Condominium Association Inc",
		"assoc_code" : "2212",
		"Address1" : "5400 Roswell Rd NE",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Dunwoody Plantation Homeowners Association Inc",
		"assoc_code" : "2101",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Sutton Pines Condominium Association, Inc.  2-28-25",
		"assoc_code" : "1637",
		"Address1" : "Dalrymple",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Dover Place Condominium Association Inc",
		"assoc_code" : "229",
		"Address1" : "Westridge Dr",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30093"
	},
	{
		"association_name" : "Lakeview Townhomes Condominium Association, Inc.   12-31-24",
		"assoc_code" : "1541",
		"Address1" : "Basswood Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Dunwoody Springs Community Association, Inc.  3-31-23",
		"assoc_code" : "1561",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "The Landings Owners Association, Inc 10-31-2022",
		"assoc_code" : "1768",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Dunwoody Square Townhomes Condominium Assoc., Inc.",
		"assoc_code" : "1123",
		"Address1" : "Roswell Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30350"
	},
	{
		"association_name" : "The Gardens Condominium Association, Inc.  3-31-23",
		"assoc_code" : "1436",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Wintergreen Condo Assn  3-31-23",
		"assoc_code" : "1824",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Bishops Gate Townhome Association, Inc  1-31-2023",
		"assoc_code" : "471",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Wieuca At Roswell Condominium Association, Inc",
		"assoc_code" : "485",
		"Address1" : "Wieuca Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "James Creek Townhome Association, Inc  3-31-24",
		"assoc_code" : "1658",
		"Address1" : "2203 Cumberland Parkway",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Centennial Station Condominium Association Inc",
		"assoc_code" : "1514",
		"Address1" : "89 Mangum St SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Ponce At Virginia Highlands Condominium Association, Inc.   12-31-24",
		"assoc_code" : "1621",
		"Address1" : "795 Ponce De Leon Pl NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Lafrance Street Lofts Condominium Association Inc  12-31-23",
		"assoc_code" : "1617",
		"Address1" : "1661 La France Street Northeast",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "A&P Lofts Condominium Assn",
		"assoc_code" : "1761",
		"Address1" : "881 Memorial Drive SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Bentley Park Property Owners Association, Inc",
		"assoc_code" : "1177",
		"Address1" : "2201 Adderbury Ct.",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30082"
	},
	{
		"association_name" : "Heritage At Vinings Neighborhood Association, Inc.  10-31-23",
		"assoc_code" : "1646",
		"Address1" : "3200 Millwood Trail",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Cityview Lofts Condominium Association Inc",
		"assoc_code" : "1885",
		"Address1" : "790 North Avenue NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Dunmore Residential Homeowners Association Inc",
		"assoc_code" : "2251",
		"Address1" : "1552 Ahern",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : "36526"
	},
	{
		"association_name" : "Firethorne Owners Association Inc  2-28-2023",
		"assoc_code" : "2256",
		"Address1" : None,
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Old Battles Village Property Owners Association",
		"assoc_code" : "2272",
		"Address1" : "205 Atwater Ave",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Summer Lake Property Owners Association Inc  9-30-23",
		"assoc_code" : "2295",
		"Address1" : "Summer Lake St",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Blackstone Lakes Owners Association Inc  4-30-23",
		"assoc_code" : "2233",
		"Address1" : None,
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Bridlewood Farms Homeowners Association Inc  2-28-2023",
		"assoc_code" : "2237",
		"Address1" : None,
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Chateau Royale Homeowners Association Inc  5-31-23",
		"assoc_code" : "2241",
		"Address1" : None,
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Fairfield Pointe Village Owners Association Inc  9-30-23",
		"assoc_code" : "2254",
		"Address1" : "7 Norman Lane",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Magnolia Trace Owners Association Inc  2-28-2023",
		"assoc_code" : "2269",
		"Address1" : None,
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Tracery Owners Association Inc   1-31-25",
		"assoc_code" : "2299",
		"Address1" : "Ornate Ave",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "3200 Clairmont North Condominium Association, Inc.",
		"assoc_code" : "1597",
		"Address1" : "3200 Clairmont Road",
		"City" : "Brookhaven",
		"State" : "GA",
		"Zip" : "30329"
	},
	{
		"association_name" : "Vickery Falls Lofts Condominium Association Inc",
		"assoc_code" : "2147",
		"Address1" : "224 Vickery Falls Dr",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Vickery Falls Owners Association Inc",
		"assoc_code" : "2149",
		"Address1" : "200 Vickery Falls Dr",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Wildcat Lake Homeowners Association Inc",
		"assoc_code" : "1863",
		"Address1" : "2083 Wildcat Falls Lane",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30043"
	},
	{
		"association_name" : "Amberleigh Community Association Inc",
		"assoc_code" : "281",
		"Address1" : "3513 Amberleigh Trace",
		"City" : "Gainesville",
		"State" : "GA",
		"Zip" : "30507"
	},
	{
		"association_name" : "Retreat At Sterling On The Lake Association Inc",
		"assoc_code" : "2078",
		"Address1" : "Welcome Rd",
		"City" : "Flowery Branch",
		"State" : "GA",
		"Zip" : "30542"
	},
	{
		"association_name" : "Lantern Walk Homeowners Association Inc.",
		"assoc_code" : "2090",
		"Address1" : "445 O'Conner Blvd",
		"City" : "Athens",
		"State" : "GA",
		"Zip" : "30607"
	},
	{
		"association_name" : "Huntington Unit Owners Association, Inc.  1-31-25",
		"assoc_code" : "1021",
		"Address1" : "3825 LaVista Road",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Heritage Crest Homeowners Association Inc",
		"assoc_code" : "1959",
		"Address1" : "3670 S Bogan Road",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "401 West Tenth Condominium Association, Inc",
		"assoc_code" : "1563",
		"Address1" : "401 10th NW Street",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30318"
	},
	{
		"association_name" : "Northlake Commons Office Condo Assn",
		"assoc_code" : "1791",
		"Address1" : "3754 Lavista Rd.",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Bottle Works Condominium Association, Inc.",
		"assoc_code" : "1572",
		"Address1" : "Mangum St SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Axis Condominium Association, Inc.",
		"assoc_code" : "1578",
		"Address1" : "Dekalb Avenue",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Axis Townhome Association, Inc.",
		"assoc_code" : "1579",
		"Address1" : "AXIS CIRCLE NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Browns Mill Village Master Community Association, Inc.  11-30-23",
		"assoc_code" : "2138",
		"Address1" : "Browns Mill Rd SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30354"
	},
	{
		"association_name" : "La France Street Homeowners Association Inc  5-31-24",
		"assoc_code" : "1829",
		"Address1" : "1463 La France Street",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Cityscapes Condominium Association, Inc.   12-31-24",
		"assoc_code" : "851",
		"Address1" : "Daniel Street",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Heights At Grant Park Homeowners Association Inc",
		"assoc_code" : "2105",
		"Address1" : "Heights Park Dr",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Cascade Falls Homeowners Association Inc",
		"assoc_code" : "286",
		"Address1" : "Cascade Fall Dr.",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Ridgecreek Condominium Association Inc  3-31-23",
		"assoc_code" : "2215",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Lanier Springs Homeowners Association Inc  2-29-24",
		"assoc_code" : "1005",
		"Address1" : "1030 Crescent Ridge Drive",
		"City" : "Buford,",
		"State" : "GA",
		"Zip" : "30518"
	},
	{
		"association_name" : "Village At Ivy Creek Community Association, Inc.",
		"assoc_code" : "2118",
		"Address1" : "3000 Ivy Crossing Drive",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Wyndham Park Community Association Inc  9-30-24",
		"assoc_code" : "2087",
		"Address1" : "Gardiner Cir",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Heritage Point Property Owners Association, Inc",
		"assoc_code" : "1324",
		"Address1" : "Freedom Pkwy",
		"City" : "Hoschton",
		"State" : "GA",
		"Zip" : "30548"
	},
	{
		"association_name" : "Buckhead Valley Hoa Inc",
		"assoc_code" : "2076",
		"Address1" : "Buckhead Valley Lane NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "The Magnolias Neighborhood Association Inc  1-31-2023",
		"assoc_code" : "1450",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Regency At Mansell Townhome Association, Inc",
		"assoc_code" : "468",
		"Address1" : "130 Finchley Dr",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30076"
	},
	{
		"association_name" : "Camden Ridge Homeowners Association, Inc.  12-31-2022",
		"assoc_code" : "1209",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Stonebrooke Commons Homeowners Association, Inc.",
		"assoc_code" : "1777",
		"Address1" : "1910 Cottage Grove Way",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Hidden Forest Community Association Inc",
		"assoc_code" : "1833",
		"Address1" : "13340 Morris Rd.",
		"City" : "Milton",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Mansie Park Community Association Inc.  6-30-24",
		"assoc_code" : "2084",
		"Address1" : "3357 Dawson Forest Rd E",
		"City" : "Dawsonville",
		"State" : "GA",
		"Zip" : "30534"
	},
	{
		"association_name" : "Oak Field Homeowners Association Inc 6-30-25",
		"assoc_code" : "2107",
		"Address1" : "3921 Oak Field Dr",
		"City" : "Loganville",
		"State" : "GA",
		"Zip" : "30052"
	},
	{
		"association_name" : "Traditions Of Braselton Community Association Inc",
		"assoc_code" : "1214",
		"Address1" : "Links Blvd",
		"City" : "Jefferson",
		"State" : "GA",
		"Zip" : "30549"
	},
	{
		"association_name" : "Clairmont Commons Association, Inc.",
		"assoc_code" : "1694",
		"Address1" : "Clairmont Ave S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35222"
	},
	{
		"association_name" : "Highland Court Association, Inc.",
		"assoc_code" : "1698",
		"Address1" : "Highland Ave",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Hollywood Villas Association, Inc.",
		"assoc_code" : "1700",
		"Address1" : "Lancaster Rd",
		"City" : "Homewood",
		"State" : "AL",
		"Zip" : "35209"
	},
	{
		"association_name" : "Highland House Association, Inc.",
		"assoc_code" : "2152",
		"Address1" : "Highland Ave S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Coutet Condominium Association Inc",
		"assoc_code" : "1983",
		"Address1" : "Clairmont Ave",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35222"
	},
	{
		"association_name" : "Mallard Creek Homeowners Association Inc",
		"assoc_code" : "2020",
		"Address1" : "Mallard Circle",
		"City" : "Tuscaloosa",
		"State" : "AL",
		"Zip" : "35405"
	},
	{
		"association_name" : "Tannehill Preserve Owners Association Inc  2-29-24",
		"assoc_code" : "1989",
		"Address1" : "Furnace Dr,",
		"City" : "McCalla",
		"State" : "AL",
		"Zip" : "35111"
	},
	{
		"association_name" : "Harli Court Association, Inc.",
		"assoc_code" : "2074",
		"Address1" : "Cliff Road S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Mainstreet Community Service Association Inc",
		"assoc_code" : "1071",
		"Address1" : "Mainstreet Park DRive",
		"City" : "Stone Mountain",
		"State" : "GA",
		"Zip" : "30088"
	},
	{
		"association_name" : "Enclave At Oakdale Community Association Inc",
		"assoc_code" : "2089",
		"Address1" : "Oakdale Rd SE & Enclave Dr",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Park Place Community Association, Inc.",
		"assoc_code" : "985",
		"Address1" : "Manhattan Parkway",
		"City" : "DECATUR",
		"State" : "GA",
		"Zip" : "30035"
	},
	{
		"association_name" : "Collier Place Homeowners Association, Inc.  4-30-23",
		"assoc_code" : "719",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Augustine Commons Townhome Association Inc",
		"assoc_code" : "1529",
		"Address1" : "3788 Augustine Pl",
		"City" : "Rex",
		"State" : "GA",
		"Zip" : "30273"
	},
	{
		"association_name" : "Cherokee Woods East Homeowners Association Inc",
		"assoc_code" : "1002",
		"Address1" : "2582 Apache Lane",
		"City" : "Lilburn",
		"State" : "GA",
		"Zip" : "30047"
	},
	{
		"association_name" : "Homeowners Association Of Windsor Creek, Inc.",
		"assoc_code" : "367",
		"Address1" : "1648 Lancaster Creek Cir SW",
		"City" : "Conyers",
		"State" : "GA",
		"Zip" : "30094"
	},
	{
		"association_name" : "Chestnut Homeowners Association, Inc.",
		"assoc_code" : "1722",
		"Address1" : "4541 Chestnut Lake Avenue",
		"City" : "Lithonia",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Medlock Park Homeowners Association, Inc.",
		"assoc_code" : "970",
		"Address1" : "4028 Medlock Woods Dr SW",
		"City" : "Snellville",
		"State" : "GA",
		"Zip" : "30039"
	},
	{
		"association_name" : "Jackson Trace Townhome Association Inc",
		"assoc_code" : "290",
		"Address1" : "1601 Jackson Trace Court",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30318"
	},
	{
		"association_name" : "Shadow Rock Lakes Hoa",
		"assoc_code" : "1742",
		"Address1" : "971 Shadow Lake Drive",
		"City" : "Lithonia",
		"State" : "GA",
		"Zip" : "30058"
	},
	{
		"association_name" : "North Village Condominium Association Inc",
		"assoc_code" : "1257",
		"Address1" : "1057 North Village Drive",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30032"
	},
	{
		"association_name" : "Blairs Bridge Condominium Association, Inc.",
		"assoc_code" : "362",
		"Address1" : "7055 Blairs View Dr.",
		"City" : "Austell",
		"State" : "GA",
		"Zip" : "30168"
	},
	{
		"association_name" : "Wexford Community Association Of College Park Inc",
		"assoc_code" : "944",
		"Address1" : "4832 Wexford Trail",
		"City" : "College Park",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Avalon At Hillandale Park Homeowners Assocation",
		"assoc_code" : "955",
		"Address1" : "456 Hillandale Park Dr.",
		"City" : "Lithonia",
		"State" : "GA",
		"Zip" : "30058"
	},
	{
		"association_name" : "Piedmont Trace Homeowners Association, Inc",
		"assoc_code" : "2021",
		"Address1" : "7742 Stone Meadow Trail",
		"City" : "Lithonia",
		"State" : "GA",
		"Zip" : "30058"
	},
	{
		"association_name" : "Fairview Estates Homeowners Association Inc",
		"assoc_code" : "1083",
		"Address1" : "10 Chandler Circle",
		"City" : "Covington",
		"State" : "GA",
		"Zip" : "30016"
	},
	{
		"association_name" : "Promenade At Rex Ridge Homeowners Association Inc",
		"assoc_code" : "206",
		"Address1" : "Rex Ridge Parkway",
		"City" : "Rex",
		"State" : "GA",
		"Zip" : "30273"
	},
	{
		"association_name" : "Clarks Creek Homeowners Association, Inc.",
		"assoc_code" : "1259",
		"Address1" : "4526 Clarks Creek Terrace",
		"City" : "Ellenwood",
		"State" : "GA",
		"Zip" : "30294"
	},
	{
		"association_name" : "River Plantation Section Four Inc   5-31-24",
		"assoc_code" : "1114",
		"Address1" : "Todd Preis Drive",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37221"
	},
	{
		"association_name" : "Towne Square Condominium Association, Inc",
		"assoc_code" : "489",
		"Address1" : "225 E Ponce de Leon Ave",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Village Park Condominium Association",
		"assoc_code" : "898",
		"Address1" : "1453 Village Park Ct.",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Village Park At Brookhaven Master Association Inc.",
		"assoc_code" : "899",
		"Address1" : "1469 Village Park Court",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Historic Decatur Condominium Association",
		"assoc_code" : "1877",
		"Address1" : "423 Clairemont Avenue, #17",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "The Clairemont Condominium Association, Inc.",
		"assoc_code" : "1426",
		"Address1" : "417 Clairemont Ave",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Village At Maplewood Condominium Association Inc   4-30-25",
		"assoc_code" : "2121",
		"Address1" : "VILLAGE BLVD SE",
		"City" : "ROME",
		"State" : "GA",
		"Zip" : "30161"
	},
	{
		"association_name" : "Autumn Creek Homeowners Association Inc",
		"assoc_code" : "1883",
		"Address1" : "84 AUTUMN CREEK DRIVE",
		"City" : "Dallas",
		"State" : "GA",
		"Zip" : "30157"
	},
	{
		"association_name" : "Condo Commons Area, Inc.  3-31-25",
		"assoc_code" : "2174",
		"Address1" : "Cypress Way East",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34110"
	},
	{
		"association_name" : "Courtwood, Inc.  3-31-25",
		"assoc_code" : "2176",
		"Address1" : "Palm View Drive",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34110"
	},
	{
		"association_name" : "Kingwood Garden Condominium Association, Inc.  3-31-23",
		"assoc_code" : "2182",
		"Address1" : None,
		"City" : "Naples",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Royal Cove Condominium Owners Association, Inc.  6-30-23",
		"assoc_code" : "2193",
		"Address1" : "7th St South",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34102"
	},
	{
		"association_name" : "Governors Preserve Neighborhood Property Owners Association Inc",
		"assoc_code" : "1849",
		"Address1" : "Barnes Trail",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30115"
	},
	{
		"association_name" : "Franklin Park Homeowners Association, Inc.",
		"assoc_code" : "1998",
		"Address1" : "Oakview Way",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "Vineyard At Yukon Homeowners Association Inc.",
		"assoc_code" : "2156",
		"Address1" : "Pleasant Grove Rd",
		"City" : "Ellijay",
		"State" : "GA",
		"Zip" : "30540"
	},
	{
		"association_name" : "Jakes Landing Community Association Inc.",
		"assoc_code" : "2169",
		"Address1" : "Ridgeway Road",
		"City" : "Ellijay",
		"State" : "GA",
		"Zip" : "30540"
	},
	{
		"association_name" : "Red Oak Estates Homeowners Association Inc  3-31-24",
		"assoc_code" : "2170",
		"Address1" : "Roberts Ridge Road",
		"City" : "Ellijay",
		"State" : "GA",
		"Zip" : "30540"
	},
	{
		"association_name" : "The Preserve At Sharp Mountain Association, Inc.",
		"assoc_code" : "1070",
		"Address1" : "1&2 The Preserve",
		"City" : "Jasper",
		"State" : "GA",
		"Zip" : "30143"
	},
	{
		"association_name" : "Meadow Brook Community Association, Inc",
		"assoc_code" : "1208",
		"Address1" : "Meadow Creek Way",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Orange Shoals Homeowners Association Inc",
		"assoc_code" : "1509",
		"Address1" : "Bayberry Point",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30115"
	},
	{
		"association_name" : "Landings At Kennesaw Mountain Homeowners Association Inc",
		"assoc_code" : "1628",
		"Address1" : "Silvaner Ave",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30152"
	},
	{
		"association_name" : "Diamond Ridge Civic Association Inc",
		"assoc_code" : "273",
		"Address1" : "700 Capri Ridge",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "Centennial Commons Homeowners Association  12-31-23",
		"assoc_code" : "758",
		"Address1" : "Centennial Commons View",
		"City" : "Acworth",
		"State" : "GA",
		"Zip" : "30102"
	},
	{
		"association_name" : "High River Homeowners Association Inc",
		"assoc_code" : "1999",
		"Address1" : "High River Rd",
		"City" : "Ellijay",
		"State" : "GA",
		"Zip" : "30540"
	},
	{
		"association_name" : "Retreat At River Green Townhome Association Inc  8-31-23",
		"assoc_code" : "2068",
		"Address1" : "River Green Ave",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "Hardage Farm Homeowners Association, Inc.",
		"assoc_code" : "660",
		"Address1" : "Hardage Farm Drive",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30064"
	},
	{
		"association_name" : "Ridenour Townpark Association Inc",
		"assoc_code" : "1496",
		"Address1" : "1710 Hedgestone Ct",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30152"
	},
	{
		"association_name" : "Middleton Homeowners Assc, Inc.  7-31-23",
		"assoc_code" : "721",
		"Address1" : "2542 Rice Mill Run",
		"City" : "Grayson",
		"State" : "GA",
		"Zip" : "30017"
	},
	{
		"association_name" : "Evian Condominium Association, Inc.  5-31-23",
		"assoc_code" : "930",
		"Address1" : "3636 Peachtree Road NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "River Stone Homeowners Association Inc  12-31-2022",
		"assoc_code" : "1843",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Paces Place Condominium Association Inc",
		"assoc_code" : "1060",
		"Address1" : "Paces Place",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "The Summit Unit Owners Association, Inc",
		"assoc_code" : "1549",
		"Address1" : "Roswell Rd",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "92 Old Ivy Road Homeowners Association, Inc.",
		"assoc_code" : "929",
		"Address1" : "Old Ivy Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Cottages At Cascade Hoa",
		"assoc_code" : "1724",
		"Address1" : "Cottesford Dr SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "Brookhaven Studios Homeowners Association, Inc",
		"assoc_code" : "437",
		"Address1" : "Millennium Way NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Ridley-Howard House Condominium Association, Inc.",
		"assoc_code" : "1098",
		"Address1" : "Ridley Howard Ct,",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Ansley House Condominium Association, Inc.",
		"assoc_code" : "881",
		"Address1" : "Lafayette Dr NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Huntingdon Park Townhomes Association, Inc",
		"assoc_code" : "464",
		"Address1" : "Howell Mill Rd NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Riviera Terrace Condominium Association, Inc",
		"assoc_code" : "456",
		"Address1" : "Briarcliff Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30329"
	},
	{
		"association_name" : "Fairway Estates Of Lenox Park Hoa, Inc.",
		"assoc_code" : "712",
		"Address1" : "Fairway Estates NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Hampton Homeowners Association Inc",
		"assoc_code" : "1425",
		"Address1" : "Hampton Creek Dr.",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Townsend Place Condo Assn",
		"assoc_code" : "1792",
		"Address1" : "Townsend Place",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Carriage Homes At River Farm Homeowners Association Inc",
		"assoc_code" : "2064",
		"Address1" : "S. River Farm Dr.",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "The Arbors At Lenox Park Hoa, Inc",
		"assoc_code" : "548",
		"Address1" : "Arbor Trce NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Creekstone Village Homeowners Association Inc  4-30-23",
		"assoc_code" : "2226",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Medlock Business Center Condominium Association Inc",
		"assoc_code" : "231",
		"Address1" : "Medlock Bridge Rd",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Townhomes At Park Place Homeowners Association Inc",
		"assoc_code" : "329",
		"Address1" : "George David Way",
		"City" : "Powder Springs",
		"State" : "GA",
		"Zip" : "30127"
	},
	{
		"association_name" : "The Deerings Condominium Association Inc",
		"assoc_code" : "1268",
		"Address1" : "Deerings Drive",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Howell Place Condominium Association",
		"assoc_code" : "754",
		"Address1" : "94 Springlake Place",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30318"
	},
	{
		"association_name" : "Huntleigh Chase Homeowners Association Inc",
		"assoc_code" : "1942",
		"Address1" : "Huntleigh Shores Lane",
		"City" : "Dallas",
		"State" : "GA",
		"Zip" : "30132"
	},
	{
		"association_name" : "Oakland Park Condominium Association, Inc.",
		"assoc_code" : "1582",
		"Address1" : "MEMORIAL DR SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Harwood Condominium Association Inc",
		"assoc_code" : "1210",
		"Address1" : "HOUSTON MILL RD",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30329"
	},
	{
		"association_name" : "The Lake Avenue Homes Homeowners Association, Inc.",
		"assoc_code" : "861",
		"Address1" : "INMAN VILLAGE PKWY NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Highland School Lofts Condominium Association Inc.",
		"assoc_code" : "891",
		"Address1" : "NORTH AVENUE NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Gramercy Park Homeowners Association Inc.",
		"assoc_code" : "1484",
		"Address1" : "Gramercy Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30341"
	},
	{
		"association_name" : "Parkway Villages Homeowners Association Inc  3-31-24",
		"assoc_code" : "1627",
		"Address1" : "Rapahoe Trail",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Enclave At Peachtree Road Homeowners Association Inc",
		"assoc_code" : "258",
		"Address1" : "Peachtree Road",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Stonebridge Creek Estates Homeowners Association Inc",
		"assoc_code" : "1255",
		"Address1" : "Stonebridge Creek Lane",
		"City" : "Lithonia",
		"State" : "GA",
		"Zip" : "30058"
	},
	{
		"association_name" : "Heritage At Roswell Neighborhood Association, Inc.  4-30-23",
		"assoc_code" : "1350",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Walk At Heritage At Roswell Condominium Assn., Inc  4-30-23",
		"assoc_code" : "1351",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Rivers Call Neighborhood Association Inc",
		"assoc_code" : "1662",
		"Address1" : "RIVERS CALL RD",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "870 Inman Residential Condominium Association Inc  4-30-24",
		"assoc_code" : "1341",
		"Address1" : "INMAN VILLAGE PARKWAY NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "870 Inman Master Condominium Association Inc.  4-30-24",
		"assoc_code" : "1343",
		"Address1" : "INMAN VILLAGE PARKWAY NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Whitefoord Townhome Association",
		"assoc_code" : "1639",
		"Address1" : "LA FRANCE STREET NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Sutherland Corner Owners Association Inc",
		"assoc_code" : "1876",
		"Address1" : "Southerland Terrace NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Inman Park Village Master Association, Inc. 10-31-24",
		"assoc_code" : "925",
		"Address1" : "PARCEL-A1, INMAN PARK VILLAGE MASTER",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Inman Park Village Lofts Condo Association  4-30-24",
		"assoc_code" : "1645",
		"Address1" : "N. HIGHLAND AVE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Piedmont Park West Loft Condominium Association, Inc.  9-30-24",
		"assoc_code" : "948",
		"Address1" : "Piedmont Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Clara Meer Condominium Association, Inc.",
		"assoc_code" : "1811",
		"Address1" : "Piedmont Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "The Frederica Condominium Association Inc.",
		"assoc_code" : "1830",
		"Address1" : "Ponce De Leon Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "71 Maddox Condominium Association Inc",
		"assoc_code" : "1854",
		"Address1" : "Maddox Dr NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Habersham Of Buckhead UOA - 09\/30\/2022",
		"assoc_code" : "1799",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Woodmont Golf And Country Club Community Association Inc  5-31-23",
		"assoc_code" : "1954",
		"Address1" : "Gaddis Road",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30115"
	},
	{
		"association_name" : "The Artisan Residential Condominium Association, Inc",
		"assoc_code" : "476",
		"Address1" : "W. PONCE DE LEON AVE",
		"City" : "DECATUR",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "The Artisan Master Condominium Association, Inc",
		"assoc_code" : "477",
		"Address1" : "W. PONCE DE LEON AVE",
		"City" : "DECATUR",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Bellingrath Town Residences Homeowners Association, Inc.",
		"assoc_code" : "1559",
		"Address1" : "Peachtree St NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Southerland Community Association Inc",
		"assoc_code" : "1938",
		"Address1" : "1900 DeKalb Avenue Northeast",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Summerhill Residential Community Association Inc.",
		"assoc_code" : "1945",
		"Address1" : "690 Fraser St SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30315"
	},
	{
		"association_name" : "Manhattan Condominium Association Inc",
		"assoc_code" : "2115",
		"Address1" : "OLDE PERIMETER WAY",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30346"
	},
	{
		"association_name" : "Clifton Condominium Association, Inc.",
		"assoc_code" : "1429",
		"Address1" : "N DECATUR RD",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Draper Lake Homeowners Association",
		"assoc_code" : "1900",
		"Address1" : "W Cedar Bend Road",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Hammocks Association Of Seagrove Beach",
		"assoc_code" : "1911",
		"Address1" : "Bramble Lane",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Seanest Village Homeowners Association Inc",
		"assoc_code" : "1918",
		"Address1" : "W. Co. Hwy 30A",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Bella Vita Condominium Owners Association, Inc  10-31-23",
		"assoc_code" : "2025",
		"Address1" : "Blue Mountain Road",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Crest Development Townhomes Owners Association, Inc.",
		"assoc_code" : "2113",
		"Address1" : "West County Highway 30A",
		"City" : "Santa Rosa Beach",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Centennial Neighborhood Association",
		"assoc_code" : "293",
		"Address1" : "Centennial Drive",
		"City" : "Peachtree City",
		"State" : "GA",
		"Zip" : "30269"
	},
	{
		"association_name" : "Townhomes At Trilith Homeowners Association Inc",
		"assoc_code" : "1727",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Trilith Owners Association Inc",
		"assoc_code" : "1755",
		"Address1" : "Heatherden Avenue",
		"City" : "Fayetteville",
		"State" : "GA",
		"Zip" : "30214"
	},
	{
		"association_name" : "The Overlook Unit Owners Association Inc",
		"assoc_code" : "1010",
		"Address1" : "Briarcliff Road NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Cottages At Lakeshore Tha",
		"assoc_code" : "1835",
		"Address1" : "Tahoe Dr",
		"City" : "NEWNAN",
		"State" : "GA",
		"Zip" : "30263"
	},
	{
		"association_name" : "Union Pointe Community Homeowners Association Inc",
		"assoc_code" : "1861",
		"Address1" : "Union Pointe Place",
		"City" : "UNION CITY",
		"State" : "GA",
		"Zip" : "30291"
	},
	{
		"association_name" : "Union Pointe Phase II Townhome Association Inc",
		"assoc_code" : "1941",
		"Address1" : "5000 Union Pointe Place",
		"City" : "UNION CITY",
		"State" : "GA",
		"Zip" : "30291"
	},
	{
		"association_name" : "Heartwood Owners Association, Inc.",
		"assoc_code" : "953",
		"Address1" : "Heartwood Drive",
		"City" : "MARIETTA",
		"State" : "GA",
		"Zip" : "30062"
	},
	{
		"association_name" : "St Charles Condominium Association",
		"assoc_code" : "1533",
		"Address1" : "St Charles Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Rivers Edge At Peachtree Creek Condo Assn, Inc",
		"assoc_code" : "998",
		"Address1" : "Rivers Edge Trail NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Borghese Condominium Association, Inc.",
		"assoc_code" : "945",
		"Address1" : "Northside Pkwy NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Chatham Village Homeowners Association Inc",
		"assoc_code" : "275",
		"Address1" : "4240 Buford Valley Way",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30518"
	},
	{
		"association_name" : "Deerings Lake Condominium Association, Inc",
		"assoc_code" : "542",
		"Address1" : "6495 Deerings Lane",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "The Del Mar Club At Harbins Homeowner's Association, Inc.",
		"assoc_code" : "2225",
		"Address1" : "1330 Del Mar Club",
		"City" : "Dacula",
		"State" : "GA",
		"Zip" : "30019"
	},
	{
		"association_name" : "Sweetwater Commons Townhomes Assn., Inc",
		"assoc_code" : "1185",
		"Address1" : "3295 Greenwich Ave",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "3400 Malone Condominium Association Inc",
		"assoc_code" : "1415",
		"Address1" : "3400 Malone Drive",
		"City" : "Chamblee",
		"State" : "GA",
		"Zip" : "30341"
	},
	{
		"association_name" : "Peachtree Forest Plantation Condo Association, Inc    7-31-25",
		"assoc_code" : "587",
		"Address1" : "101 Peachtree Forest Dr",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Pittard Hill Point Townhome Association Inc",
		"assoc_code" : "1029",
		"Address1" : "3106 Pittard Hill Point",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "Trent Village OA  4-30-25",
		"assoc_code" : "1460",
		"Address1" : "Tennighton Place",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30044"
	},
	{
		"association_name" : "Gates At Luberon Homeowners Association, Inc.  3-31-24",
		"assoc_code" : "1519",
		"Address1" : "305 Andelle Avenue",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Creekside Neighborhood Association, Inc.",
		"assoc_code" : "1874",
		"Address1" : "5220 Millsford Ct",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Towns At The Junction Community Association Inc   3-31-23",
		"assoc_code" : "1943",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Hembree Creek Condominium Association, Inc.",
		"assoc_code" : "1538",
		"Address1" : "101 Streamside Dr",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30076"
	},
	{
		"association_name" : "Governors Towne Club Homeowners Association, Inc.",
		"assoc_code" : "1534",
		"Address1" : "Tattnall Overlook",
		"City" : "Acworth",
		"State" : "GA",
		"Zip" : "30101"
	},
	{
		"association_name" : "Serrano Condominium Association Inc",
		"assoc_code" : "1668",
		"Address1" : "Abernathy Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Ross Bridge Neighborhood Association",
		"assoc_code" : "1887",
		"Address1" : "Grand Avenue",
		"City" : "Hoover",
		"State" : "AL",
		"Zip" : "35226"
	},
	{
		"association_name" : "Madison Square At Dunwoody Condominium Association, Inc.",
		"assoc_code" : "1180",
		"Address1" : "Cotillion Drive",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30338"
	},
	{
		"association_name" : "Clary Lakes Homeowners Association Inc",
		"assoc_code" : "1389",
		"Address1" : "Clary Hill Ct.",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Westbrook At Crossville Village Neighborhood Association Inc.",
		"assoc_code" : "1316",
		"Address1" : "Parker Place",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30076"
	},
	{
		"association_name" : "Winship Farms Homeowners Association, Inc.  12-31-23",
		"assoc_code" : "599",
		"Address1" : "Ascot Ct NW",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30144"
	},
	{
		"association_name" : "Kensington Parc Homeowners Association, Inc.  12-31-2022",
		"assoc_code" : "1624",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Berkshire At Sugarloaf Homeowners Association Inc",
		"assoc_code" : "1395",
		"Address1" : "Berkshire Hill Ct.",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Preserve At Fischer Mansion Condominium Association Inc.",
		"assoc_code" : "458",
		"Address1" : "Fischer Way",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30341"
	},
	{
		"association_name" : "Terremont Homeowners Association, Inc",
		"assoc_code" : "681",
		"Address1" : "Terremont Cir.",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30093"
	},
	{
		"association_name" : "Majors Mill Crossing Homeowners Association",
		"assoc_code" : "1760",
		"Address1" : "Majors Mill Drive",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Hidden Lake Unit Owners Association, Inc.",
		"assoc_code" : "1423",
		"Address1" : "Mill Pond Road",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30076"
	},
	{
		"association_name" : "Parkside At Suwanee Town Center Townhomes Association Inc",
		"assoc_code" : "1836",
		"Address1" : "Buford Hwy NE",
		"City" : "Suwannee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Vista At Windermere Ca",
		"assoc_code" : "1871",
		"Address1" : "Town Club Parkway",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Villas At Laurel Springs Homeowners Assn Inc",
		"assoc_code" : "1462",
		"Address1" : "Villa Lake Ct.",
		"City" : "Suwannee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Walden Park Community Association Inc  3-31-25",
		"assoc_code" : "1840",
		"Address1" : "Renaissance Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "The Avalon Condominium Inc",
		"assoc_code" : "1686",
		"Address1" : "13th Ave S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Highland Park Condominium Association, Inc.",
		"assoc_code" : "1699",
		"Address1" : "34th St S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Mountain Brook Condominium Association, Inc. - 09\/30\/2022",
		"assoc_code" : "1706",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Running Brook Association Inc",
		"assoc_code" : "1845",
		"Address1" : "Running Brook Rd",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35226"
	},
	{
		"association_name" : "Rosa Lee Court Condominium Association",
		"assoc_code" : "1711",
		"Address1" : "13th Ave S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Skyline-George Lofts Condominium Assn",
		"assoc_code" : "1714",
		"Address1" : "1st Ave S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35203"
	},
	{
		"association_name" : "Waterford Place Condominium Association, Inc.",
		"assoc_code" : "1796",
		"Address1" : "Waterford Place",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Doss Ferry Residential Association Inc  6-30-23",
		"assoc_code" : "1948",
		"Address1" : "Doss Ferry Pkwy",
		"City" : "Kimberly",
		"State" : "AL",
		"Zip" : "35091"
	},
	{
		"association_name" : "McCalla Trace Owners Association Inc.  6-30-23",
		"assoc_code" : "1987",
		"Address1" : "McCalla Trace Pkwy,",
		"City" : "Bessemer",
		"State" : "AL",
		"Zip" : "35022"
	},
	{
		"association_name" : "Mercantile On Morris Condominium Association Inc",
		"assoc_code" : "2043",
		"Address1" : "Morris Avenue",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35203"
	},
	{
		"association_name" : "Polo Crossings Owners Association Inc",
		"assoc_code" : "2102",
		"Address1" : "Polo Field Way",
		"City" : "Chelsea",
		"State" : "AL",
		"Zip" : "35043"
	},
	{
		"association_name" : "The Wakefield Inc",
		"assoc_code" : "1165",
		"Address1" : "Peachtree Road NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Charleston Square Condominium Association, Inc.",
		"assoc_code" : "2163",
		"Address1" : "Kingsport Drive NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Village Creek Homeowners Association, Inc  4-5-24",
		"assoc_code" : "1023",
		"Address1" : "Village Creek Trace",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Gates At Johns Creek Property Owners Association",
		"assoc_code" : "1726",
		"Address1" : "11351 Gates Terrace",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Flats At Oxley Condominium Association Inc  3-31-24",
		"assoc_code" : "2048",
		"Address1" : "Becker Place NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Oxley Community Association Inc  3-31-24",
		"assoc_code" : "2050",
		"Address1" : "Becker Place NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Flats At New Talley Station Condominium Association Inc  9-21-23",
		"assoc_code" : "2072",
		"Address1" : "151 New Street",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "New Talley Station Community Association Inc  9-21-23",
		"assoc_code" : "2075",
		"Address1" : "151 New Street",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Windgate Homeowners Association Inc  3-31-25",
		"assoc_code" : "1875",
		"Address1" : "Ashwind Trace",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "James Creek Homeowners Association Inc.  4-30-25",
		"assoc_code" : "2134",
		"Address1" : "Melody Mizer Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "House At Phipps Condominium Association, Inc.",
		"assoc_code" : "1568",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Seven Oaks Homeowners Association, Inc.",
		"assoc_code" : "847",
		"Address1" : "Seven Oaks Pkwy",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "Eagle Point Landing Homeowners Association, Inc  3-31-24",
		"assoc_code" : "411",
		"Address1" : "4375 Telida Trail",
		"City" : "Snellville",
		"State" : "GA",
		"Zip" : "30039"
	},
	{
		"association_name" : "Glenridge Heights HOA",
		"assoc_code" : "1589",
		"Address1" : "822 Northam Lane",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Turnberry Highlands Owners Association Inc",
		"assoc_code" : "1990",
		"Address1" : "Pine Mountani Circle",
		"City" : "Gardendale",
		"State" : "AL",
		"Zip" : "35071"
	},
	{
		"association_name" : "Laguna Landing Owners Association Inc",
		"assoc_code" : "2014",
		"Address1" : "Laguna Street",
		"City" : "Fort Walton Beach",
		"State" : "FL",
		"Zip" : "32548"
	},
	{
		"association_name" : "Calusa Bay Homeowners Association Inc.  12-31-23",
		"assoc_code" : "1815",
		"Address1" : "Calusa Blvd",
		"City" : "Destin",
		"State" : "FL",
		"Zip" : "32541"
	},
	{
		"association_name" : "Highland Parks At Blue Mountain Beach Owners Association Inc  2-29-24",
		"assoc_code" : "1837",
		"Address1" : "Gulfview Way",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Moorings Townhome Owners Association Inc",
		"assoc_code" : "1846",
		"Address1" : "Yacht Club Dr., NE",
		"City" : "Fort Walton Beach",
		"State" : "FL",
		"Zip" : "32548"
	},
	{
		"association_name" : "Canopies Owners Association Inc",
		"assoc_code" : "1946",
		"Address1" : "Hollyn Ct",
		"City" : "Freeport",
		"State" : "FL",
		"Zip" : "32439"
	},
	{
		"association_name" : "Eastern Lake Village Condominium Owners Association Inc",
		"assoc_code" : "1952",
		"Address1" : "E County Hwy 30A",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Magnolia Park Townhome Owners Association Inc",
		"assoc_code" : "1992",
		"Address1" : "Bent Arrow Drive",
		"City" : "Destin",
		"State" : "FL",
		"Zip" : "32541"
	},
	{
		"association_name" : "Natures Trail Owners Association Inc 12-31-24",
		"assoc_code" : "2270",
		"Address1" : "Margaret Drive",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "North Lake Homeowners Associaton Inc  3-31-23",
		"assoc_code" : "2271",
		"Address1" : None,
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Rock Creek Property Owners Association Inc  6-30-23",
		"assoc_code" : "2281",
		"Address1" : "High Pines Ridge",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Stillwater Property Owners Association Inc  2-29-24",
		"assoc_code" : "2291",
		"Address1" : "Stillwater Park Ct",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "Eastern Rock Creek Property Owners Association Inc",
		"assoc_code" : "2252",
		"Address1" : "Easton Cir",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Eastern Shore Park Owners Association Inc",
		"assoc_code" : "2253",
		"Address1" : "Easton Cir",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "St Louis Lofts Association Inc  12-31-24",
		"assoc_code" : "2292",
		"Address1" : "St Louis St.",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Whitehouse Creek Plantation Property Owners Association Inc",
		"assoc_code" : "2312",
		"Address1" : "Antebellum Blvd",
		"City" : "Bay Minette",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Highland Park At The Highlands Owners Association Inc  2-29-24",
		"assoc_code" : "2265",
		"Address1" : "Cresthaven Drive",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Wilkins Creek Estates Property Owners Association Inc  1-31-25",
		"assoc_code" : "2308",
		"Address1" : "N Lake Blvd",
		"City" : "Spanish Fort",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Country Way Condominiums",
		"assoc_code" : "2117",
		"Address1" : "Country Drive,",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37211"
	},
	{
		"association_name" : "Hickory Valley II Condo Association, Inc.",
		"assoc_code" : "2153",
		"Address1" : "Country Drive,",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37211"
	},
	{
		"association_name" : "Arlington Heights Homeowners Association",
		"assoc_code" : "1166",
		"Address1" : "Arlington Heights Drive",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37027"
	},
	{
		"association_name" : "McKays Mill Single Family Subassociation, Inc",
		"assoc_code" : "1175",
		"Address1" : "Habersham Way,",
		"City" : "NASHVILLE",
		"State" : "TN",
		"Zip" : "37067"
	},
	{
		"association_name" : "River Green Community Assn Inc",
		"assoc_code" : "1814",
		"Address1" : "Clubhouse Drive",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "Sugarloaf Residential Property Owners Association Inc.",
		"assoc_code" : "1783",
		"Address1" : "Sugarloaf Club Drive",
		"City" : "DULUTH",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "123 Luckie Street Condominium Association Inc.",
		"assoc_code" : "1440",
		"Address1" : "123 Luckie Street",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30303"
	},
	{
		"association_name" : "Keys Crossing Condominium Association Inc",
		"assoc_code" : "1477",
		"Address1" : "1331 Keys Crossing Dr NE,",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "The Village At East Atlanta Condo Association",
		"assoc_code" : "713",
		"Address1" : "1116 Village Court SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Druid Knoll Condo Association",
		"assoc_code" : "767",
		"Address1" : "1200 Druid Knoll Drive",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Glenridge Park Condominium Association Inc",
		"assoc_code" : "1890",
		"Address1" : "6800 Glenridge Drive",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Wellington Buckhead Condominium Assn Inc",
		"assoc_code" : "1802",
		"Address1" : "Roswell Rd NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Emory Parc Homeowners Association Inc - 08\/31\/22",
		"assoc_code" : "2067",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Vickery Residential Association Inc",
		"assoc_code" : "1831",
		"Address1" : "Wesley Hughes Rd",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "St Charles North Condominium Homeowners Association Inc",
		"assoc_code" : "1243",
		"Address1" : "1042-1 St Charles Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Planterra Ridge Community Association, Inc.",
		"assoc_code" : "639",
		"Address1" : "100 Terrane Ridge",
		"City" : "PEACHTREE CITY",
		"State" : "GA",
		"Zip" : "30269"
	},
	{
		"association_name" : "Three Thirty Condominium Association Ltd",
		"assoc_code" : "2209",
		"Address1" : "330 9th St NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "700 Piedmont Condominium Association, Inc.",
		"assoc_code" : "1091",
		"Address1" : "700 Piedmont Ave NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30308-4311"
	},
	{
		"association_name" : "Fieldstone Senoia Homeowners Association Inc",
		"assoc_code" : "1604",
		"Address1" : "Kenwood Trail",
		"City" : "SENOIA",
		"State" : "GA",
		"Zip" : "30276"
	},
	{
		"association_name" : "Lakeview Neighborhood Association Inc",
		"assoc_code" : "1045",
		"Address1" : "51 Covington Terrace",
		"City" : "NEWNAN",
		"State" : "GA",
		"Zip" : "30263"
	},
	{
		"association_name" : "Lakes Of White Oak Community Association, Inc",
		"assoc_code" : "1020",
		"Address1" : "11 Creek Court",
		"City" : "NEWNAN",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "752 Moreland Avenue Condominium Association Inc.",
		"assoc_code" : "1841",
		"Address1" : "752 Moreland Ave SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Greenwood Industrial Park Owners Association Inc  3-31-23",
		"assoc_code" : "1851",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Beaconsfield Property Owners Association",
		"assoc_code" : "1862",
		"Address1" : "118 Beaconsfield Drive",
		"City" : "Sharpsburg",
		"State" : "GA",
		"Zip" : "30277"
	},
	{
		"association_name" : "Hedgerow Homeowners Association Inc",
		"assoc_code" : "1034",
		"Address1" : "Hedge Sparrow Court",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30075"
	},
	{
		"association_name" : "Honours Townhouses Association, Inc.",
		"assoc_code" : "590",
		"Address1" : "43070 Honour Avenue",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Retreat At Baker Place Association, Inc.",
		"assoc_code" : "1369",
		"Address1" : "Clearwater Lane,",
		"City" : "Grovetown",
		"State" : "GA",
		"Zip" : "30813"
	},
	{
		"association_name" : "Sinclair Homeowners Association Inc  1-31-2023",
		"assoc_code" : "1995",
		"Address1" : None,
		"City" : "EVANS",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "City Federal Association, Inc.",
		"assoc_code" : "1693",
		"Address1" : "2nd Ave N",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35203"
	},
	{
		"association_name" : "River Pointe Association, Inc.",
		"assoc_code" : "1709",
		"Address1" : "River Pointe Lane",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35216"
	},
	{
		"association_name" : "River Trace Homeowners Association",
		"assoc_code" : "1710",
		"Address1" : "River Trace Cir",
		"City" : "Vestavia Hills",
		"State" : "AL",
		"Zip" : "35243"
	},
	{
		"association_name" : "Savannah Village Homeowners Association, Inc.  3-31-23",
		"assoc_code" : "1712",
		"Address1" : None,
		"City" : "MOUNTAIN BROOK",
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Seaboard Yard Townhomes Association, Inc.",
		"assoc_code" : "1713",
		"Address1" : "1st Ave S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35233"
	},
	{
		"association_name" : "Chapel Hills Community Assn",
		"assoc_code" : "1787",
		"Address1" : "Chapel Hills Parkway",
		"City" : "Fultondale",
		"State" : "AL",
		"Zip" : "35068"
	},
	{
		"association_name" : "Theatre District Lofts Owners Association Inc.  10-31-23",
		"assoc_code" : "1823",
		"Address1" : "3rd Avenue, N,",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35203"
	},
	{
		"association_name" : "Savannah Ridge Homeowner Association, Inc",
		"assoc_code" : "1972",
		"Address1" : "Ridgemont Drive",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Fieldstone Recreation Association",
		"assoc_code" : "1288",
		"Address1" : "Elder Field Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Enclave At Fieldstone Homeowners Association Inc",
		"assoc_code" : "1289",
		"Address1" : "Elder Field Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Glen At Fieldstone Homeowners Association Inc",
		"assoc_code" : "1290",
		"Address1" : "Elder Field Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Fieldstone Court Homeowners Association Inc",
		"assoc_code" : "1291",
		"Address1" : "Elder Field Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Park At Fieldstone Homeowners Association Inc",
		"assoc_code" : "1292",
		"Address1" : "Elder Field Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Preserve At Fieldstone Property Owners Inc",
		"assoc_code" : "1293",
		"Address1" : "Elder Field Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "2600 Peachtree West Homeowners Association, Inc",
		"assoc_code" : "519",
		"Address1" : "PEACHTREE RD NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Ardemore Unit Owners Association, Inc",
		"assoc_code" : "532",
		"Address1" : "Slaton Dr NW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "McGill Park Condominium Association, Inc",
		"assoc_code" : "514",
		"Address1" : "CENTRAL PARK PLACE NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Villages At Sandtown Townhome Assn, Inc.",
		"assoc_code" : "475",
		"Address1" : "Reel Lake Dr SE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "Bridle Ridge Walk Homeowners Association Inc  12-31-2022",
		"assoc_code" : "1353",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Brookmere Homeowners Association, Inc. 10-31-2022",
		"assoc_code" : "358",
		"Address1" : None,
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Legacy At The River Line Neighborhood Association Inc",
		"assoc_code" : "1817",
		"Address1" : "Century Park Place",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Tuscany Condominium Association, Inc.",
		"assoc_code" : "867",
		"Address1" : "Juniper St NE",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Village Lofts Association, Inc.",
		"assoc_code" : "1718",
		"Address1" : "Red Mountain Lane",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35223"
	},
	{
		"association_name" : "Preserve at Grayton Beach Owners Association Inc",
		"assoc_code" : "1916",
		"Address1" : "W. Co Hwy 30A",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Sunrise Beach Homeowners Association Inc",
		"assoc_code" : "1921",
		"Address1" : "Seaward Drive,",
		"City" : "SANTA ROSA BEACH",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Misty Cove Homeowners Association Inc",
		"assoc_code" : "2023",
		"Address1" : "Misty Cove",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550"
	},
	{
		"association_name" : "Riverstone At Wildwood Townhome Assoc , Inc.",
		"assoc_code" : "2221",
		"Address1" : "Riverstone Circle",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Poole Road Weatherstone Homeowners Association, Inc.",
		"assoc_code" : "1609",
		"Address1" : "Millstream Ridge,",
		"City" : "Villa Rica",
		"State" : "GA",
		"Zip" : "30180"
	},
	{
		"association_name" : "Durham Lakes Property Owners Association Inc",
		"assoc_code" : "1847",
		"Address1" : "DURHAM LAKE PKWY",
		"City" : "FAIRBURN",
		"State" : "GA",
		"Zip" : "30213"
	},
	{
		"association_name" : "Stoneybrook Homeowners Association Inc   6-11-24",
		"assoc_code" : "1612",
		"Address1" : "Stoneybrook Trace",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Loftman Loft Condominium Association, Inc.",
		"assoc_code" : "374",
		"Address1" : "158 Walker St SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Towns At Breton Ridge Homeowners Association, Inc.  7-31-24",
		"assoc_code" : "1753",
		"Address1" : "Avington Lane",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Landings At Calumet Condominium Association, Inc.",
		"assoc_code" : "1641",
		"Address1" : "100 Brentwood Dr.",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30263"
	},
	{
		"association_name" : "Stonebriar Homeowners Association, Inc",
		"assoc_code" : "2059",
		"Address1" : "131 Stonebriar Pass",
		"City" : "Fayetteville",
		"State" : "GA",
		"Zip" : "30215"
	},
	{
		"association_name" : "Castleberry Square Condominium Association",
		"assoc_code" : "687",
		"Address1" : "Mangum St SW",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Stonecrest Heights Community Association Inc",
		"assoc_code" : "1677",
		"Address1" : "2816 PARKWAY CV",
		"City" : "Lithonia",
		"State" : "GA",
		"Zip" : "30058"
	},
	{
		"association_name" : "Oxmoor Estates Homeowners Association, Inc",
		"assoc_code" : "405",
		"Address1" : "5201 Lexmark Cir",
		"City" : "ATLANTA",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Annistown Meadows Homeowners Association Inc",
		"assoc_code" : "1238",
		"Address1" : "Moon Beam Ct",
		"City" : "Snellville",
		"State" : "GA",
		"Zip" : "30039"
	},
	{
		"association_name" : "Maple Street Homeowners Association Inc",
		"assoc_code" : "1308",
		"Address1" : "10 Pearl Chambers Dr",
		"City" : "Dawsonville",
		"State" : "GA",
		"Zip" : "30534"
	},
	{
		"association_name" : "Lehaven Condominium Association Inc",
		"assoc_code" : "1266",
		"Address1" : "Lehaven Dr.",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Princeton Village Homeowners Association Inc  12-31-2022",
		"assoc_code" : "1309",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Windhover Assn",
		"assoc_code" : "2222",
		"Address1" : "Windhover Circle",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35216"
	},
	{
		"association_name" : "Lake Osprey RV Country Club Owners Association Inc",
		"assoc_code" : "2315",
		"Address1" : "Gateway Dr",
		"City" : "Elberta",
		"State" : "AL",
		"Zip" : "36530"
	},
	{
		"association_name" : "The Alden at Perimeter Park Townhome Association Inc",
		"assoc_code" : "2214",
		"Address1" : "North Peachtree Rd",
		"City" : "Chamblee",
		"State" : "GA",
		"Zip" : "30341"
	},
	{
		"association_name" : "Creekside Estates Owners Association Inc  8-31-24",
		"assoc_code" : "2336",
		"Address1" : "Stream Bank Drive",
		"City" : "Theodore",
		"State" : "AL",
		"Zip" : "36582"
	},
	{
		"association_name" : "Burton Residential Association Inc",
		"assoc_code" : "2324",
		"Address1" : "Shoreline Trail",
		"City" : "Clarkesville",
		"State" : "GA",
		"Zip" : "30523"
	},
	{
		"association_name" : "The Village at Deaton Creek Villas Association, Inc.",
		"assoc_code" : "2314",
		"Address1" : "Deaton Creek Parkway",
		"City" : "Hoschton",
		"State" : "GA",
		"Zip" : "30548"
	},
	{
		"association_name" : "Chelsea Townhome Association, Inc.",
		"assoc_code" : "2317",
		"Address1" : "110 Madison Bend",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Tapestry at Le Jardin OA",
		"assoc_code" : "2320",
		"Address1" : "950 Botanica Way",
		"City" : "Fairburn",
		"State" : "GA",
		"Zip" : "30213"
	},
	{
		"association_name" : "Dalton Place at Seagrove HOA",
		"assoc_code" : "2321",
		"Address1" : "Eastern Lake Rd",
		"City" : "Santa Rosa Beach",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Oxmoor Ridge Residential Association, Inc.",
		"assoc_code" : "2323",
		"Address1" : "Kingston Circle",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35211"
	},
	{
		"association_name" : "The Regent Unit Owner's Association, Inc",
		"assoc_code" : "2328",
		"Address1" : "Northland Drive",
		"City" : "Sandy Springs",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Cambrian Wood Condominium, Inc.  3-31-24",
		"assoc_code" : "2313",
		"Address1" : "Cambrian Way",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35242"
	},
	{
		"association_name" : "The Commons at Spring Hill Homeowners Association, Inc.  1-31-24",
		"assoc_code" : "2333",
		"Address1" : "Du Rhu Drive",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : "36608"
	},
	{
		"association_name" : "SoCe Flats Condominium Association, Inc.  3-31-25",
		"assoc_code" : "2337",
		"Address1" : "PO Box 7414",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34101-7414"
	},
	{
		"association_name" : "SoCe Flats Master Association, Inc.  3-31-25",
		"assoc_code" : "2338",
		"Address1" : "Gulfshore Blvd N",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34102"
	},
	{
		"association_name" : "Highland Plaza Association, Inc.",
		"assoc_code" : "2339",
		"Address1" : "Highland Ave",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Ballentine Pointe Homeowners Association, Inc.",
		"assoc_code" : "2322",
		"Address1" : "Baywood Crossing",
		"City" : "Hiram",
		"State" : "GA",
		"Zip" : "30141"
	},
	{
		"association_name" : "Fairways Owners Association, Inc.",
		"assoc_code" : "2346",
		"Address1" : "Chestnut Oaks Drive",
		"City" : "Hoover",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "Burnett Grant Park Condominium Association, Inc.",
		"assoc_code" : "2340",
		"Address1" : "United Ave SE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Maytime Homeowners Association, Inc.",
		"assoc_code" : "2329",
		"Address1" : "Spokane Court",
		"City" : "Franklin",
		"State" : "TN",
		"Zip" : "37069"
	},
	{
		"association_name" : "Deere Lofts Condominium Association, Inc.",
		"assoc_code" : "2342",
		"Address1" : "Nelson St SW",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "O. Park Homeowners Association, Inc.  4-30-24",
		"assoc_code" : "2344",
		"Address1" : "Masters Dr",
		"City" : "Newnan",
		"State" : "GA",
		"Zip" : "30265"
	},
	{
		"association_name" : "Johns Creek Walk Owners Association, Inc.",
		"assoc_code" : "2331",
		"Address1" : "Medlock Bridge Rd",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Johns Creek Walk Homeowners Association, Inc.",
		"assoc_code" : "2332",
		"Address1" : "Medlock Bridge Rd",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Brookside Lake Manor Community Association, Inc.",
		"assoc_code" : "2341",
		"Address1" : "Brookwater View SE",
		"City" : "Mableton",
		"State" : "GA",
		"Zip" : "30126"
	},
	{
		"association_name" : "Riverbrooke Homeowners Association, Inc.  12-31-23",
		"assoc_code" : "2325",
		"Address1" : "Brushfoot Trail",
		"City" : "Suwanee",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "The Bohemian Homeowners Association, Inc.",
		"assoc_code" : "2334",
		"Address1" : "Boulevard NE  Atlanta, GA 30312",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "505 On Fifth Building Master Association, Inc.  6-30-23",
		"assoc_code" : "2350",
		"Address1" : "5th Street S",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34101"
	},
	{
		"association_name" : "Ivey Ridge Home Owners Association, Inc.",
		"assoc_code" : "2348",
		"Address1" : "Ivey Oaks Ln",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30076"
	},
	{
		"association_name" : "505 On Fifth Residential Condominium Association, Inc.  6-30-23",
		"assoc_code" : "2351",
		"Address1" : "5th Street S",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34101"
	},
	{
		"association_name" : "40 West 12th Condominium Association, Inc.",
		"assoc_code" : "2345",
		"Address1" : "40 12th Street, NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Airline Street Master Condominium Association, Inc.",
		"assoc_code" : "2326",
		"Address1" : "#N\/A",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Bristol Southside Association, Inc.",
		"assoc_code" : "2327",
		"Address1" : "20th Street South",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35233"
	},
	{
		"association_name" : "Loma Alta Towers Owners Association, Inc.",
		"assoc_code" : "2349",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "The Ezell Townhomes at 432 Ira Street Condominium Association, Inc.",
		"assoc_code" : "2335",
		"Address1" : "Ira Street",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Preserve Place at Grayton Beach Owners' Association, Inc.",
		"assoc_code" : "2355",
		"Address1" : "W County Hwy 30A",
		"City" : "Santa Rosa",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Bristol Square Homeowners Association, Inc.  7-31-23",
		"assoc_code" : "2358",
		"Address1" : "Bristol Lane",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34112"
	},
	{
		"association_name" : "Woodlands Condominium Association, Inc.  9-30-24",
		"assoc_code" : "2356",
		"Address1" : "Woodland Rd NW",
		"City" : "Norcross",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Princeton Place at Wiggins Bay Condominium Two Association, Inc.  4-30-24",
		"assoc_code" : "2357",
		"Address1" : "Horse Creek Drive",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34110"
	},
	{
		"association_name" : "Brookwood Homeowners Association, Inc.",
		"assoc_code" : "2343",
		"Address1" : "Wolfcreek View",
		"City" : "College Park",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Pirates' Bay Community Association, Inc.  10-31-24",
		"assoc_code" : "2353",
		"Address1" : "Grand Blvd Suite 208",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550-1403"
	},
	{
		"association_name" : "Birchwood Place Homeowners Association, Inc.",
		"assoc_code" : "2352",
		"Address1" : "Birchwood Drive",
		"City" : "Loganville",
		"State" : "GA",
		"Zip" : "30052"
	},
	{
		"association_name" : "The Ridges of Blue Ridge Property Owners' Association, Inc.",
		"assoc_code" : "2361",
		"Address1" : "Old Highway 76",
		"City" : "Blue Ridge",
		"State" : "GA",
		"Zip" : "30513"
	},
	{
		"association_name" : "Big Valley of Blue Ridge Property Owners' Association, Inc.",
		"assoc_code" : "2363",
		"Address1" : "Old Highway 76",
		"City" : "Blue Ridge",
		"State" : "GA",
		"Zip" : "30513"
	},
	{
		"association_name" : "The Carriage Works Owners Association, Inc.",
		"assoc_code" : "2365",
		"Address1" : "Dauphin Street",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : "36602"
	},
	{
		"association_name" : "Bellewood Homeowners' Association, Inc.",
		"assoc_code" : "2362",
		"Address1" : "#N\/A",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Haney Walk Homeowners Association, Inc.",
		"assoc_code" : "2366",
		"Address1" : "Haney Rd",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Canton Street Commons Homeowners Association, Inc.",
		"assoc_code" : "2359",
		"Address1" : "Jasmine Garden Way",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30009"
	},
	{
		"association_name" : "Burkitt Springs Homeowners Association, Inc.",
		"assoc_code" : "2347",
		"Address1" : "Patterson St. Suite 308",
		"City" : "Nashville",
		"State" : "TN",
		"Zip" : "37203"
	},
	{
		"association_name" : "Somerset House Condominium Association, Inc.  4-30-24",
		"assoc_code" : "2364",
		"Address1" : "Beacon Pkwy East",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35209"
	},
	{
		"association_name" : "Maravilla Master Association, Inc.",
		"assoc_code" : "2409",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Marbella Condominium Association, Inc.  12-31-23",
		"assoc_code" : "2410",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Marbella Master Association, Inc.  12-31-23",
		"assoc_code" : "2411",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Paradise By The Sea Property Owners Association, Inc.",
		"assoc_code" : "2412",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Paradise Retreat at Miramar Beach Homeowners Association, Inc.  5-31-23",
		"assoc_code" : "2413",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "The Anchorage Drive Condominium Association, Inc.  5-31-24",
		"assoc_code" : "2377",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Peacock's Point Replat Homeowner's Association, Inc.",
		"assoc_code" : "2414",
		"Address1" : "Peacock's Point Drive",
		"City" : "Destin",
		"State" : "FL",
		"Zip" : "32541"
	},
	{
		"association_name" : "Aqua Villa Condominium Association, Inc.",
		"assoc_code" : "2378",
		"Address1" : "667 Nautilus Ct",
		"City" : "Fort Walton Beach",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Bayou Village Phase I Condominium Association, Inc.",
		"assoc_code" : "2379",
		"Address1" : "Bayou Drive",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Players Club on The Bay, Inc.",
		"assoc_code" : "2416",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Beach Pointe Owners Association, Inc.",
		"assoc_code" : "2380",
		"Address1" : "Scenic Hwy",
		"City" : "Destin",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Prestwick Place Homeowners Association, Inc.",
		"assoc_code" : "2417",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Retreat at Miramar Homeowners Association, Inc.",
		"assoc_code" : "2418",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Beachwalk Villas Homeowners Association, Inc.",
		"assoc_code" : "2381",
		"Address1" : "Beachwalk",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Sacred Oaks Homeowners Association, Inc.",
		"assoc_code" : "2419",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Bella Riva Condominium Owners Association, Inc.   12-31-24",
		"assoc_code" : "2382",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Breakers East Owners Association, Inc.  10-31-23",
		"assoc_code" : "2383",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Carson Oaks Homeowners Association, Inc.  12-21-23",
		"assoc_code" : "2384",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Sea Dunes\/Okaloosa Island Condominium  Owners Association, Inc.  2-28-23",
		"assoc_code" : "2420",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Cassine Garden Townhomes Owners' Association, Inc.",
		"assoc_code" : "2385",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Cessna Landing Community Association, Inc.",
		"assoc_code" : "2386",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Chateau La Mer Condominiums Association, Inc.",
		"assoc_code" : "2387",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Cobia Bay Owners Association, Inc.",
		"assoc_code" : "2388",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Seashells By The Sea Master Association, Inc.",
		"assoc_code" : "2421",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Seascape, Phase Three, Association, Inc.  12-31-24",
		"assoc_code" : "2422",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Seascape, Phase Two, Association, Inc.   8-31-24",
		"assoc_code" : "2423",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Commerce Row Owners' Association, Inc.  11-30-23",
		"assoc_code" : "2389",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Cottage Retreat at Miramar Beach Homeowners Association, Inc.",
		"assoc_code" : "2390",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Cross Creek of Freeport Owners' Association, Inc.",
		"assoc_code" : "2391",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Crystal Dunes Owners' Association, Inc.  9-30-23",
		"assoc_code" : "2392",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Destin Harbor Resort - West Owners Association, Inc.",
		"assoc_code" : "2393",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Phase 4 of Destiny East OA",
		"assoc_code" : "2394",
		"Address1" : "Scenic Gulf Drive",
		"City" : "Destin",
		"State" : "FL",
		"Zip" : "32541"
	},
	{
		"association_name" : "Destiny East Owners Association, Inc.   6-30-24",
		"assoc_code" : "2395",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Dune Pointe Owners' Association, Inc.",
		"assoc_code" : "2396",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Edgewater Beach Owners Association, Inc.  3-31-24",
		"assoc_code" : "2397",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Emerald Isle Club, Inc.",
		"assoc_code" : "2398",
		"Address1" : "Sundial Ct",
		"City" : "Fort Walton Beach",
		"State" : "GA",
		"Zip" : "32548"
	},
	{
		"association_name" : "Emerald Waters Beachside Condominiums Owners Association, Inc.",
		"assoc_code" : "2399",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Gulfplace Retreat Owners Association, Inc.",
		"assoc_code" : "2400",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Gulf Winds East Owners' Association, Inc.  4-30-23",
		"assoc_code" : "2401",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Intercoastal Pointe Condominium Owners Association, Inc.",
		"assoc_code" : "2402",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Jade East Towers Owners Association, Inc.  12-31-23",
		"assoc_code" : "2403",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Kokomo Kove Owners Association, Inc.  12-31-23",
		"assoc_code" : "2404",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Sides Moreno Point West Owners' Association, Inc.  10-31-23",
		"assoc_code" : "2426",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "The Flats at Rosemary Beach Condominium Association, Inc.",
		"assoc_code" : "2428",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "L'Atrium at Sandestin Association, Inc.",
		"assoc_code" : "2405",
		"Address1" : "L'Atrium Circle",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550"
	},
	{
		"association_name" : "Legend Creek Homeowners Association, Inc.",
		"assoc_code" : "2406",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Magnolia Bay at Sandestin Homeowners Association, Inc.  2-29-24",
		"assoc_code" : "2407",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Maravilla Condominium Association, Inc.",
		"assoc_code" : "2408",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "The Oaks at Niceville Condominium Association, Inc.",
		"assoc_code" : "2429",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "The Palms of Okaloosa Island Owners Association, Inc.",
		"assoc_code" : "2430",
		"Address1" : "670 Nautilus Ct",
		"City" : "Fort Walton Beach",
		"State" : "FL",
		"Zip" : "32548"
	},
	{
		"association_name" : "Tivoli By the Sea Condominium Association, Inc.",
		"assoc_code" : "2431",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Tivoli By The Sea II Condominium Owners Association, Inc.  1-31-24",
		"assoc_code" : "2432",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Shipwatch Phase 1 Homeowners Association, Inc.",
		"assoc_code" : "2438",
		"Address1" : "Shipwatch Ln",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550"
	},
	{
		"association_name" : "Tops'l Beach Manor Condominium Association, Inc.  7-31-23",
		"assoc_code" : "2433",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Tropical Isle Condominium Owners Association, Inc.  9-6-23",
		"assoc_code" : "2434",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Twin Lakes Townhomes Community Association, Inc.",
		"assoc_code" : "2435",
		"Address1" : "Shipwatch Ln",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550"
	},
	{
		"association_name" : "Walton Plantation Master Association, Inc. - 12-31-23",
		"assoc_code" : "2437",
		"Address1" : "W County Hwy 30A",
		"City" : "Santa Rosa Beach",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "The Villas at Vantage Pointe Homeowners Association, Inc.",
		"assoc_code" : "2436",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Shoreline Garden Townhomes Owners' Association, Inc.",
		"assoc_code" : "2425",
		"Address1" : "Gulf Shore Drive",
		"City" : "Destin",
		"State" : "FL",
		"Zip" : "32541"
	},
	{
		"association_name" : "Pinewood 30-A Condominium Association, Inc.",
		"assoc_code" : "2415",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Pines at Ridgefield Homeowners Association, Inc.",
		"assoc_code" : "2360",
		"Address1" : "W Main St, Suite 303",
		"City" : "Cartersville",
		"State" : "GA",
		"Zip" : "30120-0357"
	},
	{
		"association_name" : "Lakeside at River Green Homeowners Association, Inc.  8-31-23",
		"assoc_code" : "2367",
		"Address1" : "River Green Ave",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "Stewart's Mill Homeowner's Association, Inc.",
		"assoc_code" : "2369",
		"Address1" : "Lake Beech Drive",
		"City" : "Douglasville",
		"State" : "GA",
		"Zip" : "30135"
	},
	{
		"association_name" : "Courtyards of Vinings Owners Association, Inc.",
		"assoc_code" : "2372",
		"Address1" : "Tanglewood Drive & Courtyard Drive NW",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Beacon Lakes Property Owners Association, Inc.   1-31-25",
		"assoc_code" : "2368",
		"Address1" : "NW 129th Ave",
		"City" : "Miami",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Beacon Industrial Park Association, Inc.   1-31-25",
		"assoc_code" : "2439",
		"Address1" : "NW 12th St",
		"City" : "Doral",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "ABC Property Owners' Association, Inc.   1-31-25",
		"assoc_code" : "2373",
		"Address1" : "West Atlantic Blvd",
		"City" : "Pompano Beach",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Park Central Owners' Association, Inc.   1-31-25",
		"assoc_code" : "2375",
		"Address1" : "East Las Olas Blvd, Suite 1550",
		"City" : "Fort Lauderdale",
		"State" : "FL",
		"Zip" : "33301"
	},
	{
		"association_name" : "Blue Horse Condominium Association, Inc.",
		"assoc_code" : "2444",
		"Address1" : "Inman Village Parkway",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30307"
	},
	{
		"association_name" : "Beacon at 97th Avenue Association, Inc.  1-31-25",
		"assoc_code" : "2370",
		"Address1" : "NW 97th Ave",
		"City" : "Miami",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Tuscan Ridge Homeowners Association, Inc.  12-31-23",
		"assoc_code" : "2443",
		"Address1" : "Tuscan Ridge Dr",
		"City" : "Snellville",
		"State" : "GA",
		"Zip" : "30039"
	},
	{
		"association_name" : "Garnier's Cay Phase II Owners Association, Inc.",
		"assoc_code" : "2442",
		"Address1" : "PO Box 517",
		"City" : "Shalimar",
		"State" : "FL",
		"Zip" : "32579"
	},
	{
		"association_name" : "Beacon Centre Master Association, Inc.   1-31-25",
		"assoc_code" : "2440",
		"Address1" : "NW 17th Street",
		"City" : "Doral",
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Beckham Place at Morningside Community Association, Inc.  9-21-23",
		"assoc_code" : "2129",
		"Address1" : "Piedmont Ave NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "The Lodges at Steelwood Condominium Association, Inc.  10-31-2024",
		"assoc_code" : "2374",
		"Address1" : "Water View Drive East, Unit 10D",
		"City" : "Loxley",
		"State" : "AL",
		"Zip" : "36551"
	},
	{
		"association_name" : "Maynard Terrace Townhomes, Inc.  8-31-23",
		"assoc_code" : "2371",
		"Address1" : "Maynard Terrace SE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30317"
	},
	{
		"association_name" : "Woodehaven at Chattahoochee Crossing Property Owner's Association, Inc.",
		"assoc_code" : "2446",
		"Address1" : "Riverwood Parkway",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30096"
	},
	{
		"association_name" : "Camp Creek Business Center Owners' Association, Inc.   6-30-25",
		"assoc_code" : "2445",
		"Address1" : "Centre Pkwy",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30344"
	},
	{
		"association_name" : "Hickory Woods Neighborhood Association, Inc.",
		"assoc_code" : "2447",
		"Address1" : "307 Tupelo Pass",
		"City" : "Harlem",
		"State" : "GA",
		"Zip" : "30814"
	},
	{
		"association_name" : "Deerhaven Community Association, Inc.  12-31-24",
		"assoc_code" : "2451",
		"Address1" : "Dodson Road",
		"City" : "Union City",
		"State" : "GA",
		"Zip" : "30291"
	},
	{
		"association_name" : "Model - Destin",
		"assoc_code" : "Model-DEST",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Duncan Bridge Resort Condominium Owner's Association, Inc.",
		"assoc_code" : "2448",
		"Address1" : "Curry Highway Unit 344",
		"City" : "Jasper",
		"State" : "AL",
		"Zip" : "35503"
	},
	{
		"association_name" : "Braselton Village Community Association, Inc.  9-30-23",
		"assoc_code" : "2452",
		"Address1" : "Georgia Highway 211",
		"City" : "Braselton",
		"State" : "GA",
		"Zip" : "30517"
	},
	{
		"association_name" : "Flats at Eloise Condominium Association, Inc.  9-21-23",
		"assoc_code" : "2131",
		"Address1" : "-M Amsterdam Avenue",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Eloise at Grant Park Community Association, Inc.  9-21-23",
		"assoc_code" : "2130",
		"Address1" : "-M Amsterdam Avenue",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30306"
	},
	{
		"association_name" : "Cedar Chase Condominium Association, Inc.",
		"assoc_code" : "2450",
		"Address1" : "Cedar Chase Circle NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30324"
	},
	{
		"association_name" : "Woodlands at Chateau Elan Owners Association, Inc.",
		"assoc_code" : "2453",
		"Address1" : "Golf Club Dr",
		"City" : "Braselton",
		"State" : "GA",
		"Zip" : "30517"
	},
	{
		"association_name" : "Addies Place Homeowners Association, Inc.  11-30-23",
		"assoc_code" : "2454",
		"Address1" : "Partin Drive North",
		"City" : "Niceville",
		"State" : "FL",
		"Zip" : "32578"
	},
	{
		"association_name" : "Ashley Plantation Homeowners Association, Inc.",
		"assoc_code" : "2456",
		"Address1" : "Pine Forest Rd",
		"City" : "Pensacola",
		"State" : "FL",
		"Zip" : "32526"
	},
	{
		"association_name" : "Mooregate Square Condominium Association, Inc.",
		"assoc_code" : "2457",
		"Address1" : "Mooregate Sq. NW",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Ivy Walk at Vinings Commercial Condominium Association, Inc.",
		"assoc_code" : "2458",
		"Address1" : "Cumberland  Pkway SE, Suite 305",
		"City" : "Smyrna",
		"State" : "GA",
		"Zip" : "30080"
	},
	{
		"association_name" : "Roberts Cove Homeowners Association, Inc.  8-31-23",
		"assoc_code" : "2459",
		"Address1" : "Parks Oaks Blvd, Suite 200",
		"City" : "Tampa",
		"State" : "FL",
		"Zip" : "33610"
	},
	{
		"association_name" : "Cahaba Commons Condominium Association, Inc.",
		"assoc_code" : "2460",
		"Address1" : "US Highway 280",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35243"
	},
	{
		"association_name" : "Hedgewood Delmont Community Association, Inc.",
		"assoc_code" : "2467",
		"Address1" : "Hardman Ct NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Enclave at Wiley Bridge Homeowners Association, Inc.",
		"assoc_code" : "2462",
		"Address1" : "Wiley Bridge Rd",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30188"
	},
	{
		"association_name" : "Glen At Level Creek Homeowners Association, Inc.",
		"assoc_code" : "2455",
		"Address1" : "Glen Level Drive",
		"City" : "Sugar Hill",
		"State" : "GA",
		"Zip" : "30518"
	},
	{
		"association_name" : "Haygood Meadow Homeowners Association, Inc.   1-31-25",
		"assoc_code" : "2469",
		"Address1" : "Wesley Chapel Rd",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30062"
	},
	{
		"association_name" : "Promenade Ridge Homeowners Association, Inc.",
		"assoc_code" : "2463",
		"Address1" : "Fairlane Dr",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30064"
	},
	{
		"association_name" : "Hanover Place Homeowners Association, Inc.",
		"assoc_code" : "2449",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Overlook at Hilltop Homeowners Association, Inc.",
		"assoc_code" : "2461",
		"Address1" : "Suholden Cir NE",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "Park 840 East Owner's Association, Inc.",
		"assoc_code" : "2464",
		"Address1" : "11th Avenue N, Suite 230",
		"City" : "Nashville",
		"State" : "TN",
		"Zip" : "37203"
	},
	{
		"association_name" : "South Holiday Business Center Owners' Association, Inc.  1-31-25",
		"assoc_code" : "2470",
		"Address1" : "South Holiday Rd.",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550"
	},
	{
		"association_name" : "Cresswind Peachtree City Community Association, Inc.",
		"assoc_code" : "2468",
		"Address1" : "Cresswind Blvd",
		"City" : "Peachtree City",
		"State" : "GA",
		"Zip" : "30269"
	},
	{
		"association_name" : "Briargrove II Homeowner's Association, Inc.",
		"assoc_code" : "2471",
		"Address1" : "PO Box 8348",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : "36689"
	},
	{
		"association_name" : "SouthPark Owners Association, Inc.",
		"assoc_code" : "2466",
		"Address1" : "11th Avenue N., Suite 230",
		"City" : "Nashville",
		"State" : "TN",
		"Zip" : "37203"
	},
	{
		"association_name" : "Homeport Homeowners' Association, Inc.",
		"assoc_code" : "2473",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Buckhead Place Homeowners Association, Inc.",
		"assoc_code" : "2472",
		"Address1" : "Saxon Valley Circle",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "Camden Pond II Condominium Association, Inc.  7-31-25",
		"assoc_code" : "2477",
		"Address1" : "_",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Cotton Row Estates Homeowners Association, Inc.",
		"assoc_code" : "2476",
		"Address1" : "Story Ray Drive",
		"City" : "New Market",
		"State" : "AL",
		"Zip" : "35761"
	},
	{
		"association_name" : "Park 840 Owner's Association, Inc.",
		"assoc_code" : "2465",
		"Address1" : "_",
		"City" : None,
		"State" : "TN",
		"Zip" : None
	},
	{
		"association_name" : "Lantern Pointe Homeowners Association, Inc.",
		"assoc_code" : "2475",
		"Address1" : "Thornton Br",
		"City" : "Harvest",
		"State" : "AL",
		"Zip" : "35749"
	},
	{
		"association_name" : "Cottages at Moores Mill Homeowners Association, Inc",
		"assoc_code" : "2474",
		"Address1" : "Mill Valley Way",
		"City" : "New Market",
		"State" : "AL",
		"Zip" : "35761"
	},
	{
		"association_name" : "Summer Place Owners Association, Inc.",
		"assoc_code" : "2479",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Townhomes At Wedgewood Homeowners Association, Inc.",
		"assoc_code" : "2481",
		"Address1" : "Old Norcross Tucker Road NW",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Do Not USE - Unit Owners Association At Wedgewood Association, Inc.",
		"assoc_code" : "2480",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Wedgewood Community Recreation Association, Inc.",
		"assoc_code" : "2482",
		"Address1" : "Old Norcross Tucker Road NW",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "The Unit Owners Association at Wedgewood, Inc.",
		"assoc_code" : "2483",
		"Address1" : "Old Norcross Tucker Road NW",
		"City" : "Tucker",
		"State" : "GA",
		"Zip" : "30084"
	},
	{
		"association_name" : "Cottages at Seagrove Homeowners Association, Inc.",
		"assoc_code" : "2478",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Arlo Modern Townhome Association, Inc.",
		"assoc_code" : "2484",
		"Address1" : "Flat Shoals Rd SE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30349"
	},
	{
		"association_name" : "Highlands at Flat Shoals Community Association, Inc.",
		"assoc_code" : "2490",
		"Address1" : "Highcourt Drive",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30034"
	},
	{
		"association_name" : "The Ridges of Crystal Brook Homeowners Association, Inc.",
		"assoc_code" : "2489",
		"Address1" : "S Smith ST",
		"City" : "Chattanooga",
		"State" : "TN",
		"Zip" : "37412"
	},
	{
		"association_name" : "Towns at Peachtree Corners Homeowners Association, Inc.",
		"assoc_code" : "2491",
		"Address1" : "Peachtree Parkway",
		"City" : "Peachtree Corners",
		"State" : "GA",
		"Zip" : "30092"
	},
	{
		"association_name" : "Valor Ridge Owners Association, Inc.",
		"assoc_code" : "2486",
		"Address1" : "Cecil Bolton Drive",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : "36695"
	},
	{
		"association_name" : "Park 85 at Braselton Owners' Association, Inc.    5-31-25",
		"assoc_code" : "2492",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Braselton Business Park Owners' Association, Inc.  5-31-25",
		"assoc_code" : "2493",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Lake Cyrus Master Owners' Association, Inc.",
		"assoc_code" : "2487",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Orchard Hills Owners Association, Inc.  5-31-25",
		"assoc_code" : "2494",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Friendship Business Park Proper Owner Association, Inc.  5-31-25",
		"assoc_code" : "2495",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "The Boulevard Neighborhood Association, Inc.",
		"assoc_code" : "2485",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Towns at Glenn Abby Homeowners Association, Inc.",
		"assoc_code" : "2496",
		"Address1" : "Glenn Abby Ln",
		"City" : "Pendergrass",
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Lake Cyrus-4th Sector, First Addition Residential Association, Inc.",
		"assoc_code" : "2488",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Lake Cyrus-3rd Sector Residential Association, Inc.",
		"assoc_code" : "2497",
		"Address1" : "Waterstone Pt.",
		"City" : "Hoover",
		"State" : "AL",
		"Zip" : "35244"
	},
	{
		"association_name" : "The Owners Association Of Hawk’s Landing, Inc.",
		"assoc_code" : "2498",
		"Address1" : "Hawks Landing Drive",
		"City" : "Waynesville",
		"State" : "GA",
		"Zip" : "31566"
	},
	{
		"association_name" : "Halcyon Garden Townhome Association, Inc.",
		"assoc_code" : "2499",
		"Address1" : "Whitman Walk",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "Halcyon Garden Homeowners Association, Inc.",
		"assoc_code" : "2500",
		"Address1" : "Halcyon Garden Drive",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "Halcyon Residential Community Association, Inc.",
		"assoc_code" : "2501",
		"Address1" : "Halcyon Garden Dr",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30005"
	},
	{
		"association_name" : "Lake Cyrus-6th Sector Residential Association, Inc.",
		"assoc_code" : "2505",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Danbury Farms Homeowners Association, Inc.",
		"assoc_code" : "2504",
		"Address1" : "Norwalk Way",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Peachtree-Andrews Condominium Association, Inc.  2-28-25",
		"assoc_code" : "2506",
		"Address1" : "Peachtree Road NW Unit A-107",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30305"
	},
	{
		"association_name" : "Laurel Brooke Master Association, Inc.",
		"assoc_code" : "2503",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Austin Meadows Condominium Association, Inc.",
		"assoc_code" : "2508",
		"Address1" : "Fireoak Drive",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30032"
	},
	{
		"association_name" : "Mgmt Ctr test - Not Live",
		"assoc_code" : "9999",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Mgmt Ctr test - Live",
		"assoc_code" : "9998",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "The Retreat Neighborhood Association, Inc.",
		"assoc_code" : "2513",
		"Address1" : "Retreat Ln",
		"City" : "Gulf Shores",
		"State" : "AL",
		"Zip" : "36542"
	},
	{
		"association_name" : "Monticello Park Homeowners' Association, Inc.",
		"assoc_code" : "2511",
		"Address1" : "Browns Mills Road",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30354"
	},
	{
		"association_name" : "The Cotswolds Homeowners' Association, Inc.",
		"assoc_code" : "2510",
		"Address1" : "Cotswold Dr N",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35242"
	},
	{
		"association_name" : "Airpark East Owners Association, Inc.",
		"assoc_code" : "2507",
		"Address1" : "_",
		"City" : None,
		"State" : "TN",
		"Zip" : None
	},
	{
		"association_name" : "Floyd Station Homeowners Association, Inc.",
		"assoc_code" : "2514",
		"Address1" : "Whistle Dr",
		"City" : "Austell",
		"State" : "GA",
		"Zip" : "30106"
	},
	{
		"association_name" : "The Haven Neighborhood Association, Inc.",
		"assoc_code" : "2502",
		"Address1" : "Haven Dr",
		"City" : "Gulf Shores",
		"State" : "AL",
		"Zip" : "36542"
	},
	{
		"association_name" : "Laurel Springs Association, Inc.",
		"assoc_code" : "2512",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Oakside at Hamby Community Association, Inc.",
		"assoc_code" : "2518",
		"Address1" : "Oakland Chase",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Town Square on Glenn Abby Master Association, Inc.",
		"assoc_code" : "2515",
		"Address1" : "Old Gainesville Hwy",
		"City" : "Pendergrass",
		"State" : "GA",
		"Zip" : "30567"
	},
	{
		"association_name" : "Lafayette Creek Landing Owners' Association, Inc.",
		"assoc_code" : "2517",
		"Address1" : "Us Hwy 98 W",
		"City" : "Santa Rosa Beach",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Island Isla Condominium Association, Inc.",
		"assoc_code" : "2520",
		"Address1" : "Bluefish Drive",
		"City" : "Fort Walton Beach",
		"State" : "FL",
		"Zip" : "32548"
	},
	{
		"association_name" : "Halcyon Village Homeowners Association, Inc.",
		"assoc_code" : "2519",
		"Address1" : "Glenridge Drive NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "The Heritage at Grayson Homeowners Association, Inc.",
		"assoc_code" : "2522",
		"Address1" : "Heritage Post Lane",
		"City" : "Grayson",
		"State" : "GA",
		"Zip" : "30017"
	},
	{
		"association_name" : "Yorkshire Condominium Association, Inc.",
		"assoc_code" : "2509",
		"Address1" : "Monroe Dr",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Pebble Creek Condominium Association, Inc.",
		"assoc_code" : "2523",
		"Address1" : "Cypress Lane",
		"City" : "Jonesboro",
		"State" : "GA",
		"Zip" : "30238"
	},
	{
		"association_name" : "Coopers Landing Homeowners Association, Inc.",
		"assoc_code" : "2525",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "The Summit at Brookwood Homeowners Association, INC.",
		"assoc_code" : "2516",
		"Address1" : "Lakeheath Drive",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30041"
	},
	{
		"association_name" : "Deerhaven Phase 3 Homeowners Association, Inc.",
		"assoc_code" : "2530",
		"Address1" : "Deerhaven Pkwy",
		"City" : "Union City",
		"State" : "GA",
		"Zip" : "30213"
	},
	{
		"association_name" : "Laurel Grove Condominium Association, Inc.",
		"assoc_code" : "2527",
		"Address1" : "Carpenter Drive",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30328"
	},
	{
		"association_name" : "Houston Springs Community Association, Inc.",
		"assoc_code" : "2529",
		"Address1" : "Quail Ridge Ln",
		"City" : "Perry",
		"State" : "GA",
		"Zip" : "31069"
	},
	{
		"association_name" : "Hunt Club Homeowners Association, Inc.",
		"assoc_code" : "2528",
		"Address1" : "Hunt Club Blvd",
		"City" : "Gallatin",
		"State" : "TN",
		"Zip" : "37066"
	},
	{
		"association_name" : "Cottage Grove at Hibernia Homeowners Association, Inc.",
		"assoc_code" : "2524",
		"Address1" : "Hibernia Ave",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30030"
	},
	{
		"association_name" : "Summer Breeze Owners Association, Inc.",
		"assoc_code" : "2532",
		"Address1" : "Scenic Gulf Dr",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550"
	},
	{
		"association_name" : "Grandview at Gateway Homeowners Association, Inc.",
		"assoc_code" : "2531",
		"Address1" : "West Church Street",
		"City" : "Jasper",
		"State" : "GA",
		"Zip" : "30143"
	},
	{
		"association_name" : "Ellenwood Village Townhome Association, Inc.",
		"assoc_code" : "2526",
		"Address1" : "Ellenwood Drive",
		"City" : "Rex",
		"State" : "GA",
		"Zip" : "30273"
	},
	{
		"association_name" : "330 McGill Place Condominium Association, Inc.",
		"assoc_code" : "2521",
		"Address1" : "McGill Place NE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30312"
	},
	{
		"association_name" : "Sandy Pointe at Destin West Condominium Association, Inc.",
		"assoc_code" : "2537",
		"Address1" : "312 Bream Avenue",
		"City" : "Fort Walton Beach",
		"State" : "FL",
		"Zip" : "32548"
	},
	{
		"association_name" : "Cypress Ridge P.O.A., Inc.",
		"assoc_code" : "2533",
		"Address1" : "Cypress Ridge Rd",
		"City" : "Tifton",
		"State" : "GA",
		"Zip" : "31794"
	},
	{
		"association_name" : "Falls at Hickory Flat Homeowners Association, Inc.",
		"assoc_code" : "2538",
		"Address1" : "Dupree Drive",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30327"
	},
	{
		"association_name" : "Briarstone at Nesbit Lakes Homeowners Association, Inc.",
		"assoc_code" : "2534",
		"Address1" : "Briarstone Ridge",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Glenbrooke Homeowners Association, Inc.",
		"assoc_code" : "2543",
		"Address1" : "Dynewick Walk",
		"City" : "Roswell",
		"State" : "GA",
		"Zip" : "30007"
	},
	{
		"association_name" : "Settler's Lake Homeowners' Association, Inc.",
		"assoc_code" : "2542",
		"Address1" : "Wagon Trail",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30028"
	},
	{
		"association_name" : "Whispering Wind Homeowners' Association, Inc.",
		"assoc_code" : "2535",
		"Address1" : "W. Fowlkes Street",
		"City" : "Franklin",
		"State" : "TN",
		"Zip" : "37064"
	},
	{
		"association_name" : "Wren's Cross of Atlanta Condominium Association, Inc.",
		"assoc_code" : "2545",
		"Address1" : "Chowning Way",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30338"
	},
	{
		"association_name" : "Aberdeen Place Homeowners Association, Inc.",
		"assoc_code" : "2553",
		"Address1" : "Willet Way",
		"City" : "Foley",
		"State" : "AL",
		"Zip" : "36535"
	},
	{
		"association_name" : "Walton's Landing Owners Association, Inc.",
		"assoc_code" : "2551",
		"Address1" : "Piper Cove",
		"City" : "Santa Rosa Beach",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "The Ashford Condominium Association, Inc.  11-30-24",
		"assoc_code" : "2555",
		"Address1" : "Ashford Circle",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30338"
	},
	{
		"association_name" : "Deerfield Township Homeowners Association, Inc.",
		"assoc_code" : "2554",
		"Address1" : "Lakefield Drive",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Brookhaven at Sugarloaf Condominium Association, Inc.",
		"assoc_code" : "2552",
		"Address1" : "Brookhavenrun Cir",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Miller's Pointe Homeowners Association, Inc.",
		"assoc_code" : "2549",
		"Address1" : "Lennox Rd",
		"City" : "Conyers",
		"State" : "GA",
		"Zip" : "30094"
	},
	{
		"association_name" : "Ferguson Farms Homeowners Association, Inc.",
		"assoc_code" : "2550",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Woodland Point Townhouse Corporation",
		"assoc_code" : "2561",
		"Address1" : "Woodland Pointe Drive",
		"City" : "Nashville",
		"State" : "TN",
		"Zip" : "37214"
	},
	{
		"association_name" : "Cresswind at Lake Lanier Community Association, Inc.",
		"assoc_code" : "2541",
		"Address1" : "Cresswind Marina Drive SW",
		"City" : "Gainesville",
		"State" : "GA",
		"Zip" : "30504"
	},
	{
		"association_name" : "Greenbrier Homeowners Association, Inc.",
		"assoc_code" : "2564",
		"Address1" : "West Romana Street",
		"City" : "Pensacola",
		"State" : "FL",
		"Zip" : "32502"
	},
	{
		"association_name" : "Abberley Towneship Homeowners Association, Inc.",
		"assoc_code" : "2560",
		"Address1" : "Bossier Drive",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30004"
	},
	{
		"association_name" : "Chastain Park Condominium Association, Inc.",
		"assoc_code" : "2565",
		"Address1" : "West Wieuca Road Northeast",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30342"
	},
	{
		"association_name" : "Duo Condominium Association, Inc.",
		"assoc_code" : "2562",
		"Address1" : "Chapel Street SW",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30313"
	},
	{
		"association_name" : "Woodland Preserve Neighborhood Association, Inc.",
		"assoc_code" : "2563",
		"Address1" : "Vinings Canyon Bend",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30339"
	},
	{
		"association_name" : "Ponderosa Highlands Homeowners Association, Inc.",
		"assoc_code" : "2546",
		"Address1" : "Ponderosa Lane",
		"City" : "Morris",
		"State" : "AL",
		"Zip" : "35116"
	},
	{
		"association_name" : "Crosswinds at Cedar Creek Homeowners Association, Inc.",
		"assoc_code" : "2548",
		"Address1" : "Trailwinds Drive",
		"City" : "Bessemer",
		"State" : "AL",
		"Zip" : "35022"
	},
	{
		"association_name" : "River Oaks Community Association, Inc.  11-30-24",
		"assoc_code" : "2567",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Brookhaven Manor Homeowners Association, Inc.  7-31-25",
		"assoc_code" : "2568",
		"Address1" : "Brookhaven Walk NE",
		"City" : "Brookhaven",
		"State" : "GA",
		"Zip" : "30319"
	},
	{
		"association_name" : "The Brasfield Overlook Condominium Association, Inc.",
		"assoc_code" : "2557",
		"Address1" : "Glenwood Ave",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30316"
	},
	{
		"association_name" : "Vickery Springs Community Association, Inc.",
		"assoc_code" : "2570",
		"Address1" : "Cole Creek Lane",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Brickton Station Homeowners Association, Inc.",
		"assoc_code" : "2575",
		"Address1" : "Pilgrim Village Drive",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Water's Edge Homeowner's Association, Inc.",
		"assoc_code" : "2540",
		"Address1" : "Water's Edge Drive",
		"City" : "Stone Mountain",
		"State" : "GA",
		"Zip" : "30087"
	},
	{
		"association_name" : "Timberidge on Lanier Condominium Association, Inc.",
		"assoc_code" : "2569",
		"Address1" : "Lakeshore Dr",
		"City" : "Gainesville",
		"State" : "GA",
		"Zip" : "30506"
	},
	{
		"association_name" : "Clark's Grove Neighborhood Association, Inc.",
		"assoc_code" : "2573",
		"Address1" : "Park Street",
		"City" : "Covington",
		"State" : "GA",
		"Zip" : "30014"
	},
	{
		"association_name" : "Seagate at Clara Homeowners' Association, Inc.",
		"assoc_code" : "2536",
		"Address1" : "_",
		"City" : None,
		"State" : "FL",
		"Zip" : None
	},
	{
		"association_name" : "Planters Homeowners Association, Inc.",
		"assoc_code" : "2574",
		"Address1" : "Planters Rd",
		"City" : "Cartersville",
		"State" : "GA",
		"Zip" : "30120"
	},
	{
		"association_name" : "Mallard Landing Property Owners' Association, Inc.",
		"assoc_code" : "2571",
		"Address1" : "W. Romana St",
		"City" : "Pensacola",
		"State" : "FL",
		"Zip" : "32502"
	},
	{
		"association_name" : "McKinnon Townhomes Owners' Association, Inc.",
		"assoc_code" : "2572",
		"Address1" : "W. Romana St",
		"City" : "Pensacola",
		"State" : "FL",
		"Zip" : "32502"
	},
	{
		"association_name" : "Arborgate Condominium Association, Inc.",
		"assoc_code" : "2576",
		"Address1" : "Biscayne Dr NW Apt B3",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Edgewood East Homeowners Association, Inc.",
		"assoc_code" : "2580",
		"Address1" : "Tresa Terrace",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30066"
	},
	{
		"association_name" : "The Property Owners Association of Snowden Place, Inc.",
		"assoc_code" : "2581",
		"Address1" : "East Snowden Place",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : "36609"
	},
	{
		"association_name" : "Unit Owners Association of Heritage Square, Inc.",
		"assoc_code" : "2583",
		"Address1" : "Heritage Square",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30033"
	},
	{
		"association_name" : "Heathermoor Homeowners Association, Inc.",
		"assoc_code" : "2577",
		"Address1" : "Heathermoor Hill Dr NE",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30062"
	},
	{
		"association_name" : "Donamere Community Association, Inc.",
		"assoc_code" : "2579",
		"Address1" : "Donamere Drive",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Residences at Northwinds Summit Condominium Association, Inc.",
		"assoc_code" : "2539",
		"Address1" : "6000 Summit Pl",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30009"
	},
	{
		"association_name" : "The Park at East Paces Condominium Association, Inc.",
		"assoc_code" : "2566",
		"Address1" : "E. Paces Circle",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30326"
	},
	{
		"association_name" : "Fernhurst Townhome Association, Inc.",
		"assoc_code" : "2588",
		"Address1" : "Hazel Drive",
		"City" : "McDonough",
		"State" : "GA",
		"Zip" : "30253"
	},
	{
		"association_name" : "Legacy at Thaxton Reserve Homeowners Association, Inc.",
		"assoc_code" : "2582",
		"Address1" : "Wewatta St Atlanta",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30331"
	},
	{
		"association_name" : "Towns at Ivy Creek Homeowners Association, Inc.",
		"assoc_code" : "2589",
		"Address1" : "Gravel Springs Rd",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Castleberry Hills Homeowners Association, Inc.",
		"assoc_code" : "2587",
		"Address1" : "Lawrenceville Highway",
		"City" : "Lawrenceville",
		"State" : "GA",
		"Zip" : "30044"
	},
	{
		"association_name" : "North Forest Condominum Association, Inc.",
		"assoc_code" : "2584",
		"Address1" : "North Forest Trail",
		"City" : "Dunwoody",
		"State" : "GA",
		"Zip" : "30338"
	},
	{
		"association_name" : "2108 Defoors Ferry Townhomes HOA, Inc.",
		"assoc_code" : "2590",
		"Address1" : "Lilly Way NW",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30318"
	},
	{
		"association_name" : "Quail Landing Homeowners' Association, Inc.  2-28-25",
		"assoc_code" : "2591",
		"Address1" : "Romana St",
		"City" : "Pensacola",
		"State" : "FL",
		"Zip" : "32502"
	},
	{
		"association_name" : "Asbury Oak Townhome Association, Inc.",
		"assoc_code" : "2598",
		"Address1" : "Asbury Oak Lane",
		"City" : "Chattanooga",
		"State" : "TN",
		"Zip" : "37419"
	},
	{
		"association_name" : "Stonehaven Homeowners Association, Inc.  4-30-25",
		"assoc_code" : "2593",
		"Address1" : "Romana Street",
		"City" : "Pensacola",
		"State" : "FL",
		"Zip" : "32502"
	},
	{
		"association_name" : "Stonehaven Homeowners Association, Inc.  4-30-25",
		"assoc_code" : "2593",
		"Address1" : "Wickman Avenue",
		"City" : "Gulf Shores",
		"State" : "AL",
		"Zip" : "36542"
	},
	{
		"association_name" : "Live Oak Estates Homeowners Association, Inc.  1-31-25",
		"assoc_code" : "2592",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Lost Garden Villas Owners Association, Inc.",
		"assoc_code" : "2586",
		"Address1" : "Popp's Ferry Road",
		"City" : "Biloxi",
		"State" : "MS",
		"Zip" : "39532"
	},
	{
		"association_name" : "Pelican Landing Townhomes Owners Association, Inc.",
		"assoc_code" : "2585",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Westchester Place Homeowners Association, Inc.  1-31-25",
		"assoc_code" : "2599",
		"Address1" : "Excelsior Court SW",
		"City" : "Snellville",
		"State" : "GA",
		"Zip" : "30039"
	},
	{
		"association_name" : "Kennesaw\/75 Property Owners Association, Inc.",
		"assoc_code" : "2597",
		"Address1" : "Kennesaw 75 Pkwy",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30144"
	},
	{
		"association_name" : "Norton Lake Community Association, Inc.",
		"assoc_code" : "2603",
		"Address1" : "Cessna Drive",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30114"
	},
	{
		"association_name" : "The Lofts at Third & Broad Residential Condominium Association, Inc.",
		"assoc_code" : "2602",
		"Address1" : "East Third Avenue, Unit 306",
		"City" : "Rome",
		"State" : "GA",
		"Zip" : "30161"
	},
	{
		"association_name" : "The Lofts at Third & Broad Master Condominium Association, Inc.",
		"assoc_code" : "2601",
		"Address1" : "East Third Avenue, Unit 306",
		"City" : "Rome",
		"State" : "GA",
		"Zip" : "30161"
	},
	{
		"association_name" : "Hinton Farm Community Property Owners' Association, Inc.",
		"assoc_code" : "2594",
		"Address1" : "Fence Rd NE",
		"City" : "Dacula",
		"State" : "GA",
		"Zip" : "30019"
	},
	{
		"association_name" : "Crane Landing Owners Association, Inc.",
		"assoc_code" : "2605",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Marina Village at LaGrange Bayou Association, Inc.",
		"assoc_code" : "2595",
		"Address1" : "Oaktree Blvd",
		"City" : "Freeport",
		"State" : "FL",
		"Zip" : "32439"
	},
	{
		"association_name" : "Jamestowne Association, Inc.",
		"assoc_code" : "2578",
		"Address1" : "Cottage Hill Rd",
		"City" : "Mobile",
		"State" : "AL",
		"Zip" : "36609"
	},
	{
		"association_name" : "Eastmore Owners Association, Inc.",
		"assoc_code" : "2604",
		"Address1" : "Spruce Drive",
		"City" : "Conyers",
		"State" : "GA",
		"Zip" : "30094"
	},
	{
		"association_name" : "Three Points at Chosewood Community Association, Inc.",
		"assoc_code" : "2544",
		"Address1" : "McDonough Blvd SE",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30315"
	},
	{
		"association_name" : "Oakhill Townhomes Homeowners Association, Inc.",
		"assoc_code" : "2606",
		"Address1" : "Ashmore Dr.",
		"City" : "Nashville",
		"State" : "TN",
		"Zip" : "37211"
	},
	{
		"association_name" : "28th at Brookwood Townhome Community Association, Inc.",
		"assoc_code" : "2607",
		"Address1" : "28th St NW",
		"City" : "Atlanta",
		"State" : "GA",
		"Zip" : "30309"
	},
	{
		"association_name" : "Stonebrier at Sugarloaf Neighborhood Association, Inc.",
		"assoc_code" : "2610",
		"Address1" : "Briergate Drive",
		"City" : "Duluth",
		"State" : "GA",
		"Zip" : "30097"
	},
	{
		"association_name" : "Towns at Creekside Homeowners Association, Inc.",
		"assoc_code" : "2613",
		"Address1" : "Van Fleet Cir",
		"City" : "Doraville",
		"State" : "GA",
		"Zip" : "30360"
	},
	{
		"association_name" : "Sea Mist Condominium Owners' Association, Inc.  4-30-25",
		"assoc_code" : "2600",
		"Address1" : "East County Highway 30A",
		"City" : "Seacrest",
		"State" : "FL",
		"Zip" : "32461"
	},
	{
		"association_name" : "Talla Pointe Owners Association, Inc.",
		"assoc_code" : "2611",
		"Address1" : "_",
		"City" : None,
		"State" : "AL",
		"Zip" : None
	},
	{
		"association_name" : "Rocky Ridge Homeowners Association, Inc.",
		"assoc_code" : "2608",
		"Address1" : "_",
		"City" : None,
		"State" : "GA",
		"Zip" : None
	},
	{
		"association_name" : "Eagle's Ridge Property Owners' Association, Inc.",
		"assoc_code" : "2614",
		"Address1" : "Commercial Park Dr",
		"City" : "Fairhope",
		"State" : "AL",
		"Zip" : "36532"
	},
	{
		"association_name" : "Horizon's Edge Homeowners' Association, Inc.",
		"assoc_code" : "2615",
		"Address1" : "Horizon's Edge",
		"City" : "Milton",
		"State" : "FL",
		"Zip" : "32583"
	},
	{
		"association_name" : "Abbey Brook II Homeowners Association, Inc.",
		"assoc_code" : "2559",
		"Address1" : "FInchley Drive",
		"City" : "Athens",
		"State" : "AL",
		"Zip" : "35613"
	},
	{
		"association_name" : "Founders Station Condominium Association, Inc.",
		"assoc_code" : "2618",
		"Address1" : "1st Ave North",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35202"
	},
	{
		"association_name" : "Heron Walk Owners Association, Inc.",
		"assoc_code" : "2612",
		"Address1" : "Heron Walk Dr.",
		"City" : "Miramar Beach",
		"State" : "FL",
		"Zip" : "32550"
	},
	{
		"association_name" : "Riversong Unit Owners Association, Inc.",
		"assoc_code" : "2609",
		"Address1" : "Riversong Dr.",
		"City" : "Alpharetta",
		"State" : "GA",
		"Zip" : "30022"
	},
	{
		"association_name" : "Stoney Creek Community Association, Inc.    6-30-25",
		"assoc_code" : "2617",
		"Address1" : "Lost Creek Drive",
		"City" : "Woodstock",
		"State" : "GA",
		"Zip" : "30181"
	},
	{
		"association_name" : "Hidden Beach Villas Homeowners Assocation, Inc.",
		"assoc_code" : "2596",
		"Address1" : "East Hwy 30A",
		"City" : "Santa Rosa Beach",
		"State" : "FL",
		"Zip" : "32459"
	},
	{
		"association_name" : "Westbury Neighborhood Association, Inc.  1-31-25",
		"assoc_code" : "2616",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Model - Mississippi",
		"assoc_code" : "Model-MS",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Naples Sunrise, Inc.  3-31-25",
		"assoc_code" : "2620",
		"Address1" : "Palm Drive",
		"City" : "Naples",
		"State" : "FL",
		"Zip" : "34112"
	},
	{
		"association_name" : "Sawnee Corners Condominium Association, Inc.",
		"assoc_code" : "2619",
		"Address1" : "Sawnee Corners Drive",
		"City" : "Cumming",
		"State" : "GA",
		"Zip" : "30040"
	},
	{
		"association_name" : "Parkbrook Homeowners Association, Inc.",
		"assoc_code" : "2622",
		"Address1" : "Preserve Dr.",
		"City" : "Panama City",
		"State" : "FL",
		"Zip" : "32404"
	},
	{
		"association_name" : "Kingsridge on Highland Condominium Association",
		"assoc_code" : "2621",
		"Address1" : "Highland Ave S",
		"City" : "Birmingham",
		"State" : "AL",
		"Zip" : "35205"
	},
	{
		"association_name" : "Dansby Valley Homeowners Association, Inc.",
		"assoc_code" : "2547",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Brookmere at Johns Creek Homeowners Association, Inc.",
		"assoc_code" : "2624",
		"Address1" : "Lake Oak Landing",
		"City" : "Johns Creek",
		"State" : "GA",
		"Zip" : "30024"
	},
	{
		"association_name" : "Bucks Run Reserve Homeowners' Association, Inc.  3-31-25",
		"assoc_code" : "2623",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Links Golf Villas Condominium Owners Association, Inc.",
		"assoc_code" : "2625",
		"Address1" : "200 Peninsula Blvd Bldg’s C-F",
		"City" : "Gulf Shores",
		"State" : "AL",
		"Zip" : "36542"
	},
	{
		"association_name" : "Poplar Springs Community Association, Inc.",
		"assoc_code" : "2629",
		"Address1" : "Patti Parkway",
		"City" : "Decatur",
		"State" : "GA",
		"Zip" : "30034"
	},
	{
		"association_name" : "New Bedford Recreation Association, Inc.",
		"assoc_code" : "2628",
		"Address1" : "Forest Pond Dr",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30068"
	},
	{
		"association_name" : "Hosch Reserve Homeowners Association Inc.",
		"assoc_code" : "2633",
		"Address1" : "Old Thompson Mill Road",
		"City" : "Buford",
		"State" : "GA",
		"Zip" : "30519"
	},
	{
		"association_name" : "Cannon Gate Condominium Association, Inc.",
		"assoc_code" : "2632",
		"Address1" : "Cavalry Drive",
		"City" : "Marietta",
		"State" : "GA",
		"Zip" : "30064"
	},
	{
		"association_name" : "Creekside Community Association, Inc.",
		"assoc_code" : "2630",
		"Address1" : "Creekside Village Dr. NW",
		"City" : "Kennesaw",
		"State" : "GA",
		"Zip" : "30144"
	},
	{
		"association_name" : "Waypoint Homeowners Association",
		"assoc_code" : "2631",
		"Address1" : "Lumen Lane",
		"City" : "Panama City Beach",
		"State" : "FL",
		"Zip" : "32408"
	},
	{
		"association_name" : "Brookhill Landing West Homeowners Association, Inc.",
		"assoc_code" : "2558",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Smoke Rise Farms Community Association, Inc.",
		"assoc_code" : "2634",
		"Address1" : "Rutland Trace",
		"City" : "Lithonia",
		"State" : "GA",
		"Zip" : "30058"
	},
	{
		"association_name" : "Pecan Grove Property Owners' Association, Inc.",
		"assoc_code" : "2636",
		"Address1" : "Cresta Way",
		"City" : "Silver Hill",
		"State" : "AL",
		"Zip" : "36576"
	},
	{
		"association_name" : "Grove at Bella Terra Homeowners' Association, Inc.",
		"assoc_code" : "2640",
		"Address1" : "Wicker Park Drive",
		"City" : "Cantonment",
		"State" : "FL",
		"Zip" : "32533"
	},
	{
		"association_name" : "Bayou Ridge Homeowners' Association, Inc.",
		"assoc_code" : "2642",
		"Address1" : "W. Romana St. Pensacola",
		"City" : None,
		"State" : "FL",
		"Zip" : "32502"
	},
	{
		"association_name" : "Lakes of Stonebridge Master Association, Inc.",
		"assoc_code" : "2626",
		"Address1" : "S Deshon Rd",
		"City" : "Stone Mountain",
		"State" : "GA",
		"Zip" : "30087"
	},
	{
		"association_name" : "Sarah Farms Phase II Property Owners Association, Inc.",
		"assoc_code" : "2639",
		"Address1" : "Brusselwood Drive",
		"City" : "FOLEY",
		"State" : "AL",
		"Zip" : "36535"
	},
	{
		"association_name" : "The Park at Chestnut Mountain Homeowners Association, Inc.",
		"assoc_code" : "2635",
		"Address1" : "The Park at Chestnut Mountain",
		"City" : "Flowery Branch",
		"State" : "GA",
		"Zip" : "30542"
	},
	{
		"association_name" : "Melrose Property Owners Association, Inc.",
		"assoc_code" : "2638",
		"Address1" : "Melrose Creek Drive",
		"City" : "Stockbridge",
		"State" : "GA",
		"Zip" : "30218"
	},
	{
		"association_name" : "Southwood at Arbor Walk Property Owners' Association, Inc.",
		"assoc_code" : "2641",
		"Address1" : "Camino Street",
		"City" : "Foley",
		"State" : "AL",
		"Zip" : "36535"
	},
	{
		"association_name" : "Pointe Park Homeowners Association, Inc.",
		"assoc_code" : "2637",
		"Address1" : "Union Pointe Place",
		"City" : "Union City",
		"State" : "GA",
		"Zip" : "30291"
	},
	{
		"association_name" : "Soleil Belmont Park Community Association, Inc.",
		"assoc_code" : "2645",
		"Address1" : "Soleil Blvd",
		"City" : "Canton",
		"State" : "GA",
		"Zip" : "30115"
	},
	{
		"association_name" : "Crown Park Homeowners Association, Inc.",
		"assoc_code" : "2644",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Stables at Happy Valley Homeowners Association, Inc.",
		"assoc_code" : "2647",
		"Address1" : "Turner Ridge Road & Saddlebred Way",
		"City" : "Rossville",
		"State" : "GA",
		"Zip" : "30741"
	},
	{
		"association_name" : "Hastings Manor Homeowners Association, Inc.",
		"assoc_code" : "2646",
		"Address1" : "Hastings Mnr Ln",
		"City" : "Hampton",
		"State" : "GA",
		"Zip" : "30228"
	},
	{
		"association_name" : "Windswept Estates Property Owners Association, Inc.",
		"assoc_code" : "2649",
		"Address1" : "Coastal Breeze Dr",
		"City" : "Freeport",
		"State" : "FL",
		"Zip" : "32439"
	},
	{
		"association_name" : "Wintercrest Condominium Association, Inc.",
		"assoc_code" : "2652",
		"Address1" : "Guilderoy Lane",
		"City" : "Austell",
		"State" : "GA",
		"Zip" : "30106"
	},
	{
		"association_name" : "Summit View PUD Homeowners Asscociation, Inc.",
		"assoc_code" : "2650",
		"Address1" : "640 Tasso Ln NE",
		"City" : "Cleveland",
		"State" : "TN",
		"Zip" : "37312"
	},
	{
		"association_name" : "Magnolia Ridge Phase 1 Property Owners Association, Inc.",
		"assoc_code" : "2654",
		"Address1" : "Alwyn Cashe Ave",
		"City" : "Panama City",
		"State" : "FL",
		"Zip" : "32404"
	},
	{
		"association_name" : "Big Cove Station Homeowners Association, Inc.",
		"assoc_code" : "2651",
		"Address1" : "Pine Run Ln",
		"City" : "Owens Cross Roads",
		"State" : "AL",
		"Zip" : "35763"
	},
	{
		"association_name" : "Diamante Owners Association Inc.",
		"assoc_code" : "2643",
		"Address1" : "Diamante Blvd",
		"City" : "Daphne",
		"State" : "AL",
		"Zip" : "36526"
	},
	{
		"association_name" : "Homeowners' Association of Villa Del Mar, Inc.",
		"assoc_code" : "2648",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Autumn Fields Homeowners' Association, Inc.",
		"assoc_code" : "2656",
		"Address1" : "Eden Street \/ Clover Field Lane",
		"City" : "Summerdale",
		"State" : "AL",
		"Zip" : "36580"
	},
	{
		"association_name" : "Martintown Ridge Neighborhood Association, Inc.",
		"assoc_code" : "2657",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	},
	{
		"association_name" : "Cross Creek Phase 2 Homeowners Association, Inc.",
		"assoc_code" : "2655",
		"Address1" : None,
		"City" : None,
		"State" : None,
		"Zip" : None
	}
]
    
    count = 0
    for record in data :
        if record['assoc_code'].isdigit() :
            property_obj = Property.objects.filter(property_code=record['assoc_code']).first()
            if property_obj :
                count += 1
                property_obj.address = record['Address1']
                property_obj.city = record['City']
                property_obj.state = record['State']
                property_obj.zip_code = record['Zip']
                property_obj.save()
                
                full_address = f"{property_obj.address}, {property_obj.city}, {property_obj.state}"
                lat, lon = geocode_address(full_address)
                if lat is not None :
                    property_obj.latitude = lat
                    property_obj.longitude = lon
                    property_obj.location = Point(lon, lat)
                    property_obj.save()
                    
    print(count)


def add_property_count() :
    data = [
	{
		"AssocID" : -1,
		"AssocCode" : "000",
		"OwnerCount" : 4
	},
	{
		"AssocID" : 1,
		"AssocCode" : "999",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 2,
		"AssocCode" : "396",
		"OwnerCount" : 1093
	},
	{
		"AssocID" : 3,
		"AssocCode" : "RMTest",
		"OwnerCount" : 1
	},
	{
		"AssocID" : 4,
		"AssocCode" : "1584",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 5,
		"AssocCode" : "1719",
		"OwnerCount" : 158
	},
	{
		"AssocID" : 6,
		"AssocCode" : "1759",
		"OwnerCount" : 221
	},
	{
		"AssocID" : 7,
		"AssocCode" : "1807",
		"OwnerCount" : 31
	},
	{
		"AssocID" : 8,
		"AssocCode" : "1616",
		"OwnerCount" : 162
	},
	{
		"AssocID" : 9,
		"AssocCode" : "877",
		"OwnerCount" : 109
	},
	{
		"AssocID" : 10,
		"AssocCode" : "1822",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 11,
		"AssocCode" : "1682",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 12,
		"AssocCode" : "1980",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 13,
		"AssocCode" : "420",
		"OwnerCount" : 143
	},
	{
		"AssocID" : 14,
		"AssocCode" : "461",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 15,
		"AssocCode" : "1886",
		"OwnerCount" : 1078
	},
	{
		"AssocID" : 16,
		"AssocCode" : "1929",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 17,
		"AssocCode" : "1981",
		"OwnerCount" : 183
	},
	{
		"AssocID" : 18,
		"AssocCode" : "2140",
		"OwnerCount" : 462
	},
	{
		"AssocID" : 20,
		"AssocCode" : "1953",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 21,
		"AssocCode" : "2244",
		"OwnerCount" : 282
	},
	{
		"AssocID" : 22,
		"AssocCode" : "2279",
		"OwnerCount" : 182
	},
	{
		"AssocID" : 23,
		"AssocCode" : "2293",
		"OwnerCount" : 450
	},
	{
		"AssocID" : 24,
		"AssocCode" : "2294",
		"OwnerCount" : 476
	},
	{
		"AssocID" : 25,
		"AssocCode" : "2238",
		"OwnerCount" : 92
	},
	{
		"AssocID" : 26,
		"AssocCode" : "2245",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 27,
		"AssocCode" : "2229",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 28,
		"AssocCode" : "2305",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 29,
		"AssocCode" : "2137",
		"OwnerCount" : 559
	},
	{
		"AssocID" : 30,
		"AssocCode" : "571",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 31,
		"AssocCode" : "916",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 32,
		"AssocCode" : "995",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 33,
		"AssocCode" : "996",
		"OwnerCount" : 79
	},
	{
		"AssocID" : 34,
		"AssocCode" : "1669",
		"OwnerCount" : 754
	},
	{
		"AssocID" : 35,
		"AssocCode" : "460",
		"OwnerCount" : 377
	},
	{
		"AssocID" : 36,
		"AssocCode" : "233",
		"OwnerCount" : 196
	},
	{
		"AssocID" : 37,
		"AssocCode" : "1774",
		"OwnerCount" : 75
	},
	{
		"AssocID" : 38,
		"AssocCode" : "1013",
		"OwnerCount" : 170
	},
	{
		"AssocID" : 39,
		"AssocCode" : "1148",
		"OwnerCount" : 67
	},
	{
		"AssocID" : 40,
		"AssocCode" : "759",
		"OwnerCount" : 297
	},
	{
		"AssocID" : 41,
		"AssocCode" : "1819",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 42,
		"AssocCode" : "2154",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 43,
		"AssocCode" : "2139",
		"OwnerCount" : 339
	},
	{
		"AssocID" : 44,
		"AssocCode" : "1569",
		"OwnerCount" : 252
	},
	{
		"AssocID" : 45,
		"AssocCode" : "1643",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 46,
		"AssocCode" : "1813",
		"OwnerCount" : 88
	},
	{
		"AssocID" : 47,
		"AssocCode" : "1497",
		"OwnerCount" : 81
	},
	{
		"AssocID" : 48,
		"AssocCode" : "1468",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 49,
		"AssocCode" : "1665",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 50,
		"AssocCode" : "1738",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 51,
		"AssocCode" : "1748",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 52,
		"AssocCode" : "1767",
		"OwnerCount" : 226
	},
	{
		"AssocID" : 53,
		"AssocCode" : "2011",
		"OwnerCount" : 292
	},
	{
		"AssocID" : 54,
		"AssocCode" : "1599",
		"OwnerCount" : 144
	},
	{
		"AssocID" : 55,
		"AssocCode" : "1844",
		"OwnerCount" : 290
	},
	{
		"AssocID" : 56,
		"AssocCode" : "1411",
		"OwnerCount" : 418
	},
	{
		"AssocID" : 57,
		"AssocCode" : "1605",
		"OwnerCount" : 214
	},
	{
		"AssocID" : 58,
		"AssocCode" : "961",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 59,
		"AssocCode" : "1674",
		"OwnerCount" : 146
	},
	{
		"AssocID" : 60,
		"AssocCode" : "1993",
		"OwnerCount" : 125
	},
	{
		"AssocID" : 61,
		"AssocCode" : "1007",
		"OwnerCount" : 119
	},
	{
		"AssocID" : 62,
		"AssocCode" : "1528",
		"OwnerCount" : 371
	},
	{
		"AssocID" : 63,
		"AssocCode" : "855",
		"OwnerCount" : 156
	},
	{
		"AssocID" : 64,
		"AssocCode" : "868",
		"OwnerCount" : 98
	},
	{
		"AssocID" : 65,
		"AssocCode" : "1729",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 66,
		"AssocCode" : "1470",
		"OwnerCount" : 152
	},
	{
		"AssocID" : 67,
		"AssocCode" : "2019",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 68,
		"AssocCode" : "2046",
		"OwnerCount" : 31
	},
	{
		"AssocID" : 69,
		"AssocCode" : "2047",
		"OwnerCount" : 71
	},
	{
		"AssocID" : 70,
		"AssocCode" : "1507",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 71,
		"AssocCode" : "1965",
		"OwnerCount" : 78
	},
	{
		"AssocID" : 72,
		"AssocCode" : "2057",
		"OwnerCount" : 407
	},
	{
		"AssocID" : 73,
		"AssocCode" : "1492",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 74,
		"AssocCode" : "730",
		"OwnerCount" : 156
	},
	{
		"AssocID" : 75,
		"AssocCode" : "982",
		"OwnerCount" : 176
	},
	{
		"AssocID" : 76,
		"AssocCode" : "1263",
		"OwnerCount" : 107
	},
	{
		"AssocID" : 77,
		"AssocCode" : "1635",
		"OwnerCount" : 112
	},
	{
		"AssocID" : 78,
		"AssocCode" : "554",
		"OwnerCount" : 94
	},
	{
		"AssocID" : 79,
		"AssocCode" : "828",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 80,
		"AssocCode" : "1473",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 81,
		"AssocCode" : "1913",
		"OwnerCount" : 49
	},
	{
		"AssocID" : 82,
		"AssocCode" : "1932",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 83,
		"AssocCode" : "2032",
		"OwnerCount" : 37
	},
	{
		"AssocID" : 84,
		"AssocCode" : "2141",
		"OwnerCount" : 118
	},
	{
		"AssocID" : 85,
		"AssocCode" : "1730",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 86,
		"AssocCode" : "264",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 87,
		"AssocCode" : "498",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 88,
		"AssocCode" : "806",
		"OwnerCount" : 301
	},
	{
		"AssocID" : 89,
		"AssocCode" : "889",
		"OwnerCount" : 86
	},
	{
		"AssocID" : 90,
		"AssocCode" : "2128",
		"OwnerCount" : 271
	},
	{
		"AssocID" : 91,
		"AssocCode" : "274",
		"OwnerCount" : 275
	},
	{
		"AssocID" : 92,
		"AssocCode" : "1652",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 93,
		"AssocCode" : "882",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 94,
		"AssocCode" : "1285",
		"OwnerCount" : 197
	},
	{
		"AssocID" : 95,
		"AssocCode" : "1707",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 96,
		"AssocCode" : "2005",
		"OwnerCount" : 448
	},
	{
		"AssocID" : 97,
		"AssocCode" : "2006",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 98,
		"AssocCode" : "2039",
		"OwnerCount" : 59
	},
	{
		"AssocID" : 99,
		"AssocCode" : "1832",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 100,
		"AssocCode" : "1765",
		"OwnerCount" : 1837
	},
	{
		"AssocID" : 101,
		"AssocCode" : "2079",
		"OwnerCount" : 174
	},
	{
		"AssocID" : 102,
		"AssocCode" : "2095",
		"OwnerCount" : 146
	},
	{
		"AssocID" : 103,
		"AssocCode" : "447",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 104,
		"AssocCode" : "2018",
		"OwnerCount" : 382
	},
	{
		"AssocID" : 105,
		"AssocCode" : "2171",
		"OwnerCount" : 359
	},
	{
		"AssocID" : 106,
		"AssocCode" : "1912",
		"OwnerCount" : 101
	},
	{
		"AssocID" : 107,
		"AssocCode" : "1914",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 108,
		"AssocCode" : "2227",
		"OwnerCount" : 154
	},
	{
		"AssocID" : 109,
		"AssocCode" : "2240",
		"OwnerCount" : 189
	},
	{
		"AssocID" : 110,
		"AssocCode" : "2243",
		"OwnerCount" : 64
	},
	{
		"AssocID" : 111,
		"AssocCode" : "2283",
		"OwnerCount" : 31
	},
	{
		"AssocID" : 112,
		"AssocCode" : "2311",
		"OwnerCount" : 71
	},
	{
		"AssocID" : 113,
		"AssocCode" : "2287",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 114,
		"AssocCode" : "2235",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 115,
		"AssocCode" : "2242",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 116,
		"AssocCode" : "2246",
		"OwnerCount" : 149
	},
	{
		"AssocID" : 117,
		"AssocCode" : "2289",
		"OwnerCount" : 254
	},
	{
		"AssocID" : 118,
		"AssocCode" : "2290",
		"OwnerCount" : 223
	},
	{
		"AssocID" : 119,
		"AssocCode" : "2310",
		"OwnerCount" : 44
	},
	{
		"AssocID" : 120,
		"AssocCode" : "2302",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 121,
		"AssocCode" : "2231",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 122,
		"AssocCode" : "2248",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 123,
		"AssocCode" : "2275",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 124,
		"AssocCode" : "2276",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 125,
		"AssocCode" : "2303",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 126,
		"AssocCode" : "2306",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 127,
		"AssocCode" : "2277",
		"OwnerCount" : 157
	},
	{
		"AssocID" : 128,
		"AssocCode" : "1320",
		"OwnerCount" : 415
	},
	{
		"AssocID" : 129,
		"AssocCode" : "2160",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 130,
		"AssocCode" : "1471",
		"OwnerCount" : 433
	},
	{
		"AssocID" : 131,
		"AssocCode" : "2114",
		"OwnerCount" : 92
	},
	{
		"AssocID" : 132,
		"AssocCode" : "234",
		"OwnerCount" : 137
	},
	{
		"AssocID" : 133,
		"AssocCode" : "1794",
		"OwnerCount" : 148
	},
	{
		"AssocID" : 134,
		"AssocCode" : "931",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 135,
		"AssocCode" : "933",
		"OwnerCount" : 14
	},
	{
		"AssocID" : 136,
		"AssocCode" : "2173",
		"OwnerCount" : 57
	},
	{
		"AssocID" : 137,
		"AssocCode" : "2181",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 138,
		"AssocCode" : "2213",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 139,
		"AssocCode" : "2191",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 140,
		"AssocCode" : "2203",
		"OwnerCount" : 61
	},
	{
		"AssocID" : 141,
		"AssocCode" : "1655",
		"OwnerCount" : 232
	},
	{
		"AssocID" : 142,
		"AssocCode" : "536",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 143,
		"AssocCode" : "1483",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 144,
		"AssocCode" : "2142",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 145,
		"AssocCode" : "2135",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 147,
		"AssocCode" : "1580",
		"OwnerCount" : 89
	},
	{
		"AssocID" : 148,
		"AssocCode" : "673",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 149,
		"AssocCode" : "698",
		"OwnerCount" : 103
	},
	{
		"AssocID" : 150,
		"AssocCode" : "943",
		"OwnerCount" : 153
	},
	{
		"AssocID" : 151,
		"AssocCode" : "310",
		"OwnerCount" : 133
	},
	{
		"AssocID" : 152,
		"AssocCode" : "1152",
		"OwnerCount" : 126
	},
	{
		"AssocID" : 153,
		"AssocCode" : "808",
		"OwnerCount" : 145
	},
	{
		"AssocID" : 154,
		"AssocCode" : "1442",
		"OwnerCount" : 78
	},
	{
		"AssocID" : 155,
		"AssocCode" : "1525",
		"OwnerCount" : 107
	},
	{
		"AssocID" : 156,
		"AssocCode" : "1958",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 157,
		"AssocCode" : "1459",
		"OwnerCount" : 23
	},
	{
		"AssocID" : 158,
		"AssocCode" : "1474",
		"OwnerCount" : 120
	},
	{
		"AssocID" : 159,
		"AssocCode" : "455",
		"OwnerCount" : 223
	},
	{
		"AssocID" : 160,
		"AssocCode" : "1026",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 161,
		"AssocCode" : "804",
		"OwnerCount" : 170
	},
	{
		"AssocID" : 162,
		"AssocCode" : "1734",
		"OwnerCount" : 101
	},
	{
		"AssocID" : 163,
		"AssocCode" : "1526",
		"OwnerCount" : 137
	},
	{
		"AssocID" : 164,
		"AssocCode" : "389",
		"OwnerCount" : 122
	},
	{
		"AssocID" : 165,
		"AssocCode" : "1333",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 166,
		"AssocCode" : "1530",
		"OwnerCount" : 302
	},
	{
		"AssocID" : 167,
		"AssocCode" : "1879",
		"OwnerCount" : 44
	},
	{
		"AssocID" : 168,
		"AssocCode" : "2125",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 170,
		"AssocCode" : "1155",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 171,
		"AssocCode" : "1203",
		"OwnerCount" : 811
	},
	{
		"AssocID" : 172,
		"AssocCode" : "353",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 173,
		"AssocCode" : "1157",
		"OwnerCount" : 736
	},
	{
		"AssocID" : 174,
		"AssocCode" : "2230",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 175,
		"AssocCode" : "2228",
		"OwnerCount" : 14
	},
	{
		"AssocID" : 176,
		"AssocCode" : "1687",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 177,
		"AssocCode" : "1688",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 178,
		"AssocCode" : "1689",
		"OwnerCount" : 36
	},
	{
		"AssocID" : 179,
		"AssocCode" : "1697",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 180,
		"AssocCode" : "1704",
		"OwnerCount" : 62
	},
	{
		"AssocID" : 181,
		"AssocCode" : "1716",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 182,
		"AssocCode" : "1930",
		"OwnerCount" : 76
	},
	{
		"AssocID" : 183,
		"AssocCode" : "2239",
		"OwnerCount" : 116
	},
	{
		"AssocID" : 184,
		"AssocCode" : "2286",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 185,
		"AssocCode" : "2318",
		"OwnerCount" : 216
	},
	{
		"AssocID" : 186,
		"AssocCode" : "2247",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 187,
		"AssocCode" : "2268",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 188,
		"AssocCode" : "2285",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 189,
		"AssocCode" : "2309",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 190,
		"AssocCode" : "2260",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 191,
		"AssocCode" : "2298",
		"OwnerCount" : 79
	},
	{
		"AssocID" : 192,
		"AssocCode" : "1581",
		"OwnerCount" : 420
	},
	{
		"AssocID" : 193,
		"AssocCode" : "1234",
		"OwnerCount" : 108
	},
	{
		"AssocID" : 194,
		"AssocCode" : "1386",
		"OwnerCount" : 135
	},
	{
		"AssocID" : 195,
		"AssocCode" : "2053",
		"OwnerCount" : 74
	},
	{
		"AssocID" : 196,
		"AssocCode" : "2054",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 197,
		"AssocCode" : "2055",
		"OwnerCount" : 2
	},
	{
		"AssocID" : 198,
		"AssocCode" : "1183",
		"OwnerCount" : 369
	},
	{
		"AssocID" : 199,
		"AssocCode" : "1449",
		"OwnerCount" : 499
	},
	{
		"AssocID" : 200,
		"AssocCode" : "227",
		"OwnerCount" : 321
	},
	{
		"AssocID" : 201,
		"AssocCode" : "857",
		"OwnerCount" : 1951
	},
	{
		"AssocID" : 202,
		"AssocCode" : "435",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 203,
		"AssocCode" : "436",
		"OwnerCount" : 168
	},
	{
		"AssocID" : 204,
		"AssocCode" : "1789",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 205,
		"AssocCode" : "488",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 206,
		"AssocCode" : "1611",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 207,
		"AssocCode" : "433",
		"OwnerCount" : 145
	},
	{
		"AssocID" : 208,
		"AssocCode" : "1649",
		"OwnerCount" : 14
	},
	{
		"AssocID" : 209,
		"AssocCode" : "517",
		"OwnerCount" : 95
	},
	{
		"AssocID" : 210,
		"AssocCode" : "1779",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 211,
		"AssocCode" : "568",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 212,
		"AssocCode" : "1407",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 213,
		"AssocCode" : "562",
		"OwnerCount" : 240
	},
	{
		"AssocID" : 214,
		"AssocCode" : "1398",
		"OwnerCount" : 66
	},
	{
		"AssocID" : 215,
		"AssocCode" : "1905",
		"OwnerCount" : 43
	},
	{
		"AssocID" : 216,
		"AssocCode" : "1907",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 217,
		"AssocCode" : "1908",
		"OwnerCount" : 43
	},
	{
		"AssocID" : 218,
		"AssocCode" : "1909",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 219,
		"AssocCode" : "1919",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 220,
		"AssocCode" : "1934",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 221,
		"AssocCode" : "1976",
		"OwnerCount" : 37
	},
	{
		"AssocID" : 222,
		"AssocCode" : "354",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 223,
		"AssocCode" : "1656",
		"OwnerCount" : 197
	},
	{
		"AssocID" : 224,
		"AssocCode" : "1602",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 225,
		"AssocCode" : "2010",
		"OwnerCount" : 176
	},
	{
		"AssocID" : 226,
		"AssocCode" : "924",
		"OwnerCount" : 104
	},
	{
		"AssocID" : 227,
		"AssocCode" : "1771",
		"OwnerCount" : 91
	},
	{
		"AssocID" : 228,
		"AssocCode" : "1332",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 229,
		"AssocCode" : "2094",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 230,
		"AssocCode" : "270",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 231,
		"AssocCode" : "381",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 232,
		"AssocCode" : "494",
		"OwnerCount" : 251
	},
	{
		"AssocID" : 233,
		"AssocCode" : "755",
		"OwnerCount" : 461
	},
	{
		"AssocID" : 234,
		"AssocCode" : "1505",
		"OwnerCount" : 138
	},
	{
		"AssocID" : 235,
		"AssocCode" : "1094",
		"OwnerCount" : 120
	},
	{
		"AssocID" : 236,
		"AssocCode" : "2144",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 237,
		"AssocCode" : "1107",
		"OwnerCount" : 143
	},
	{
		"AssocID" : 238,
		"AssocCode" : "1160",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 239,
		"AssocCode" : "429",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 240,
		"AssocCode" : "1297",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 241,
		"AssocCode" : "324",
		"OwnerCount" : 2263
	},
	{
		"AssocID" : 242,
		"AssocCode" : "1322",
		"OwnerCount" : 151
	},
	{
		"AssocID" : 243,
		"AssocCode" : "1623",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 244,
		"AssocCode" : "445",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 245,
		"AssocCode" : "1240",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 246,
		"AssocCode" : "1086",
		"OwnerCount" : 66
	},
	{
		"AssocID" : 247,
		"AssocCode" : "1176",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 248,
		"AssocCode" : "1577",
		"OwnerCount" : 253
	},
	{
		"AssocID" : 249,
		"AssocCode" : "1739",
		"OwnerCount" : 204
	},
	{
		"AssocID" : 250,
		"AssocCode" : "365",
		"OwnerCount" : 182
	},
	{
		"AssocID" : 251,
		"AssocCode" : "282",
		"OwnerCount" : 245
	},
	{
		"AssocID" : 252,
		"AssocCode" : "968",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 253,
		"AssocCode" : "2110",
		"OwnerCount" : 254
	},
	{
		"AssocID" : 254,
		"AssocCode" : "392",
		"OwnerCount" : 124
	},
	{
		"AssocID" : 255,
		"AssocCode" : "1095",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 256,
		"AssocCode" : "778",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 257,
		"AssocCode" : "1809",
		"OwnerCount" : 113
	},
	{
		"AssocID" : 258,
		"AssocCode" : "1891",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 259,
		"AssocCode" : "364",
		"OwnerCount" : 203
	},
	{
		"AssocID" : 260,
		"AssocCode" : "927",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 261,
		"AssocCode" : "1723",
		"OwnerCount" : 142
	},
	{
		"AssocID" : 262,
		"AssocCode" : "1826",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 263,
		"AssocCode" : "805",
		"OwnerCount" : 158
	},
	{
		"AssocID" : 264,
		"AssocCode" : "321",
		"OwnerCount" : 193
	},
	{
		"AssocID" : 265,
		"AssocCode" : "988",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 266,
		"AssocCode" : "1650",
		"OwnerCount" : 36
	},
	{
		"AssocID" : 267,
		"AssocCode" : "1084",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 268,
		"AssocCode" : "711",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 269,
		"AssocCode" : "1661",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 270,
		"AssocCode" : "1951",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 271,
		"AssocCode" : "2045",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 272,
		"AssocCode" : "558",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 273,
		"AssocCode" : "633",
		"OwnerCount" : 107
	},
	{
		"AssocID" : 274,
		"AssocCode" : "1869",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 275,
		"AssocCode" : "1963",
		"OwnerCount" : 182
	},
	{
		"AssocID" : 276,
		"AssocCode" : "1223",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 277,
		"AssocCode" : "1850",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 278,
		"AssocCode" : "1856",
		"OwnerCount" : 7
	},
	{
		"AssocID" : 279,
		"AssocCode" : "1330",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 280,
		"AssocCode" : "1346",
		"OwnerCount" : 277
	},
	{
		"AssocID" : 281,
		"AssocCode" : "1344",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 282,
		"AssocCode" : "2036",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 283,
		"AssocCode" : "450",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 284,
		"AssocCode" : "402",
		"OwnerCount" : 62
	},
	{
		"AssocID" : 285,
		"AssocCode" : "598",
		"OwnerCount" : 163
	},
	{
		"AssocID" : 286,
		"AssocCode" : "991",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 287,
		"AssocCode" : "1790",
		"OwnerCount" : 37
	},
	{
		"AssocID" : 288,
		"AssocCode" : "1282",
		"OwnerCount" : 103
	},
	{
		"AssocID" : 289,
		"AssocCode" : "2003",
		"OwnerCount" : 249
	},
	{
		"AssocID" : 290,
		"AssocCode" : "791",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 291,
		"AssocCode" : "1625",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 292,
		"AssocCode" : "1969",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 293,
		"AssocCode" : "2145",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 294,
		"AssocCode" : "1097",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 295,
		"AssocCode" : "1186",
		"OwnerCount" : 66
	},
	{
		"AssocID" : 296,
		"AssocCode" : "1756",
		"OwnerCount" : 241
	},
	{
		"AssocID" : 297,
		"AssocCode" : "971",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 298,
		"AssocCode" : "2000",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 299,
		"AssocCode" : "2002",
		"OwnerCount" : 141
	},
	{
		"AssocID" : 300,
		"AssocCode" : "2056",
		"OwnerCount" : 147
	},
	{
		"AssocID" : 301,
		"AssocCode" : "766",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 302,
		"AssocCode" : "1025",
		"OwnerCount" : 120
	},
	{
		"AssocID" : 303,
		"AssocCode" : "428",
		"OwnerCount" : 14
	},
	{
		"AssocID" : 304,
		"AssocCode" : "1803",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 305,
		"AssocCode" : "2026",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 306,
		"AssocCode" : "543",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 307,
		"AssocCode" : "987",
		"OwnerCount" : 36
	},
	{
		"AssocID" : 308,
		"AssocCode" : "2159",
		"OwnerCount" : 96
	},
	{
		"AssocID" : 309,
		"AssocCode" : "1745",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 310,
		"AssocCode" : "1352",
		"OwnerCount" : 329
	},
	{
		"AssocID" : 311,
		"AssocCode" : "1224",
		"OwnerCount" : 141
	},
	{
		"AssocID" : 312,
		"AssocCode" : "1795",
		"OwnerCount" : 345
	},
	{
		"AssocID" : 314,
		"AssocCode" : "2091",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 315,
		"AssocCode" : "1418",
		"OwnerCount" : 218
	},
	{
		"AssocID" : 316,
		"AssocCode" : "1287",
		"OwnerCount" : 259
	},
	{
		"AssocID" : 317,
		"AssocCode" : "1855",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 318,
		"AssocCode" : "1881",
		"OwnerCount" : 54
	},
	{
		"AssocID" : 319,
		"AssocCode" : "2224",
		"OwnerCount" : 99
	},
	{
		"AssocID" : 320,
		"AssocCode" : "1764",
		"OwnerCount" : 315
	},
	{
		"AssocID" : 321,
		"AssocCode" : "1782",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 322,
		"AssocCode" : "2007",
		"OwnerCount" : 129
	},
	{
		"AssocID" : 323,
		"AssocCode" : "2037",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 324,
		"AssocCode" : "2096",
		"OwnerCount" : 141
	},
	{
		"AssocID" : 325,
		"AssocCode" : "2097",
		"OwnerCount" : 155
	},
	{
		"AssocID" : 326,
		"AssocCode" : "2103",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 327,
		"AssocCode" : "2030",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 328,
		"AssocCode" : "1705",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 329,
		"AssocCode" : "1717",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 330,
		"AssocCode" : "1927",
		"OwnerCount" : 478
	},
	{
		"AssocID" : 331,
		"AssocCode" : "2022",
		"OwnerCount" : 166
	},
	{
		"AssocID" : 332,
		"AssocCode" : "1964",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 333,
		"AssocCode" : "2008",
		"OwnerCount" : 121
	},
	{
		"AssocID" : 334,
		"AssocCode" : "2009",
		"OwnerCount" : 119
	},
	{
		"AssocID" : 335,
		"AssocCode" : "1988",
		"OwnerCount" : 119
	},
	{
		"AssocID" : 336,
		"AssocCode" : "2033",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 337,
		"AssocCode" : "1246",
		"OwnerCount" : 401
	},
	{
		"AssocID" : 338,
		"AssocCode" : "1372",
		"OwnerCount" : 95
	},
	{
		"AssocID" : 339,
		"AssocCode" : "1892",
		"OwnerCount" : 140
	},
	{
		"AssocID" : 340,
		"AssocCode" : "1986",
		"OwnerCount" : 106
	},
	{
		"AssocID" : 341,
		"AssocCode" : "1884",
		"OwnerCount" : 283
	},
	{
		"AssocID" : 342,
		"AssocCode" : "1750",
		"OwnerCount" : 132
	},
	{
		"AssocID" : 343,
		"AssocCode" : "1853",
		"OwnerCount" : 198
	},
	{
		"AssocID" : 344,
		"AssocCode" : "1357",
		"OwnerCount" : 126
	},
	{
		"AssocID" : 345,
		"AssocCode" : "1675",
		"OwnerCount" : 140
	},
	{
		"AssocID" : 346,
		"AssocCode" : "1821",
		"OwnerCount" : 223
	},
	{
		"AssocID" : 347,
		"AssocCode" : "1399",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 348,
		"AssocCode" : "2158",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 349,
		"AssocCode" : "2208",
		"OwnerCount" : 102
	},
	{
		"AssocID" : 350,
		"AssocCode" : "2216",
		"OwnerCount" : 127
	},
	{
		"AssocID" : 351,
		"AssocCode" : "1364",
		"OwnerCount" : 884
	},
	{
		"AssocID" : 352,
		"AssocCode" : "1979",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 353,
		"AssocCode" : "1984",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 355,
		"AssocCode" : "1758",
		"OwnerCount" : 279
	},
	{
		"AssocID" : 356,
		"AssocCode" : "2119",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 357,
		"AssocCode" : "1982",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 358,
		"AssocCode" : "1145",
		"OwnerCount" : 162
	},
	{
		"AssocID" : 359,
		"AssocCode" : "1570",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 360,
		"AssocCode" : "2205",
		"OwnerCount" : 6
	},
	{
		"AssocID" : 361,
		"AssocCode" : "2127",
		"OwnerCount" : 104
	},
	{
		"AssocID" : 362,
		"AssocCode" : "1249",
		"OwnerCount" : 54
	},
	{
		"AssocID" : 363,
		"AssocCode" : "2255",
		"OwnerCount" : 402
	},
	{
		"AssocID" : 364,
		"AssocCode" : "2257",
		"OwnerCount" : 144
	},
	{
		"AssocID" : 365,
		"AssocCode" : "2297",
		"OwnerCount" : 92
	},
	{
		"AssocID" : 366,
		"AssocCode" : "2250",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 367,
		"AssocCode" : "2261",
		"OwnerCount" : 118
	},
	{
		"AssocID" : 368,
		"AssocCode" : "2288",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 369,
		"AssocCode" : "2300",
		"OwnerCount" : 140
	},
	{
		"AssocID" : 370,
		"AssocCode" : "2301",
		"OwnerCount" : 73
	},
	{
		"AssocID" : 371,
		"AssocCode" : "1375",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 372,
		"AssocCode" : "859",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 373,
		"AssocCode" : "947",
		"OwnerCount" : 175
	},
	{
		"AssocID" : 374,
		"AssocCode" : "871",
		"OwnerCount" : 135
	},
	{
		"AssocID" : 375,
		"AssocCode" : "272",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 376,
		"AssocCode" : "1731",
		"OwnerCount" : 226
	},
	{
		"AssocID" : 377,
		"AssocCode" : "731",
		"OwnerCount" : 99
	},
	{
		"AssocID" : 378,
		"AssocCode" : "695",
		"OwnerCount" : 98
	},
	{
		"AssocID" : 379,
		"AssocCode" : "2004",
		"OwnerCount" : 69
	},
	{
		"AssocID" : 380,
		"AssocCode" : "1376",
		"OwnerCount" : 958
	},
	{
		"AssocID" : 381,
		"AssocCode" : "288",
		"OwnerCount" : 331
	},
	{
		"AssocID" : 382,
		"AssocCode" : "566",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 383,
		"AssocCode" : "588",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 384,
		"AssocCode" : "2206",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 385,
		"AssocCode" : "244",
		"OwnerCount" : 140
	},
	{
		"AssocID" : 386,
		"AssocCode" : "1336",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 387,
		"AssocCode" : "1093",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 388,
		"AssocCode" : "812",
		"OwnerCount" : 328
	},
	{
		"AssocID" : 389,
		"AssocCode" : "1397",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 390,
		"AssocCode" : "1839",
		"OwnerCount" : 358
	},
	{
		"AssocID" : 391,
		"AssocCode" : "1402",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 392,
		"AssocCode" : "219",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 393,
		"AssocCode" : "1773",
		"OwnerCount" : 350
	},
	{
		"AssocID" : 394,
		"AssocCode" : "1644",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 395,
		"AssocCode" : "1058",
		"OwnerCount" : 52
	},
	{
		"AssocID" : 396,
		"AssocCode" : "1852",
		"OwnerCount" : 67
	},
	{
		"AssocID" : 397,
		"AssocCode" : "1629",
		"OwnerCount" : 129
	},
	{
		"AssocID" : 398,
		"AssocCode" : "1608",
		"OwnerCount" : 240
	},
	{
		"AssocID" : 399,
		"AssocCode" : "1975",
		"OwnerCount" : 236
	},
	{
		"AssocID" : 400,
		"AssocCode" : "2083",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 401,
		"AssocCode" : "1478",
		"OwnerCount" : 158
	},
	{
		"AssocID" : 402,
		"AssocCode" : "1620",
		"OwnerCount" : 219
	},
	{
		"AssocID" : 403,
		"AssocCode" : "1413",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 404,
		"AssocCode" : "1233",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 405,
		"AssocCode" : "775",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 406,
		"AssocCode" : "1947",
		"OwnerCount" : 28
	},
	{
		"AssocID" : 407,
		"AssocCode" : "569",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 408,
		"AssocCode" : "680",
		"OwnerCount" : 107
	},
	{
		"AssocID" : 409,
		"AssocCode" : "2112",
		"OwnerCount" : 92
	},
	{
		"AssocID" : 410,
		"AssocCode" : "2210",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 411,
		"AssocCode" : "1212",
		"OwnerCount" : 85
	},
	{
		"AssocID" : 412,
		"AssocCode" : "1985",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 413,
		"AssocCode" : "1174",
		"OwnerCount" : 325
	},
	{
		"AssocID" : 414,
		"AssocCode" : "1443",
		"OwnerCount" : 293
	},
	{
		"AssocID" : 415,
		"AssocCode" : "245",
		"OwnerCount" : 190
	},
	{
		"AssocID" : 416,
		"AssocCode" : "246",
		"OwnerCount" : 113
	},
	{
		"AssocID" : 418,
		"AssocCode" : "291",
		"OwnerCount" : 180
	},
	{
		"AssocID" : 419,
		"AssocCode" : "1751",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 420,
		"AssocCode" : "1510",
		"OwnerCount" : 600
	},
	{
		"AssocID" : 421,
		"AssocCode" : "1553",
		"OwnerCount" : 332
	},
	{
		"AssocID" : 422,
		"AssocCode" : "1141",
		"OwnerCount" : 108
	},
	{
		"AssocID" : 423,
		"AssocCode" : "1820",
		"OwnerCount" : 118
	},
	{
		"AssocID" : 424,
		"AssocCode" : "318",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 425,
		"AssocCode" : "2133",
		"OwnerCount" : 342
	},
	{
		"AssocID" : 426,
		"AssocCode" : "2157",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 427,
		"AssocCode" : "1889",
		"OwnerCount" : 4
	},
	{
		"AssocID" : 428,
		"AssocCode" : "1574",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 429,
		"AssocCode" : "1949",
		"OwnerCount" : 150
	},
	{
		"AssocID" : 430,
		"AssocCode" : "334",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 431,
		"AssocCode" : "1273",
		"OwnerCount" : 188
	},
	{
		"AssocID" : 432,
		"AssocCode" : "2052",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 433,
		"AssocCode" : "1197",
		"OwnerCount" : 76
	},
	{
		"AssocID" : 434,
		"AssocCode" : "1780",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 435,
		"AssocCode" : "2104",
		"OwnerCount" : 1080
	},
	{
		"AssocID" : 436,
		"AssocCode" : "2146",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 437,
		"AssocCode" : "2167",
		"OwnerCount" : 73
	},
	{
		"AssocID" : 438,
		"AssocCode" : "1933",
		"OwnerCount" : 174
	},
	{
		"AssocID" : 439,
		"AssocCode" : "1978",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 440,
		"AssocCode" : "2051",
		"OwnerCount" : 129
	},
	{
		"AssocID" : 441,
		"AssocCode" : "2062",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 442,
		"AssocCode" : "2071",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 443,
		"AssocCode" : "928",
		"OwnerCount" : 148
	},
	{
		"AssocID" : 444,
		"AssocCode" : "1571",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 445,
		"AssocCode" : "1757",
		"OwnerCount" : 130
	},
	{
		"AssocID" : 446,
		"AssocCode" : "1775",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 447,
		"AssocCode" : "423",
		"OwnerCount" : 43
	},
	{
		"AssocID" : 448,
		"AssocCode" : "412",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 449,
		"AssocCode" : "717",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 450,
		"AssocCode" : "2077",
		"OwnerCount" : 119
	},
	{
		"AssocID" : 451,
		"AssocCode" : "1430",
		"OwnerCount" : 309
	},
	{
		"AssocID" : 452,
		"AssocCode" : "1520",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 453,
		"AssocCode" : "2060",
		"OwnerCount" : 76
	},
	{
		"AssocID" : 454,
		"AssocCode" : "2234",
		"OwnerCount" : 210
	},
	{
		"AssocID" : 455,
		"AssocCode" : "2249",
		"OwnerCount" : 163
	},
	{
		"AssocID" : 456,
		"AssocCode" : "2259",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 457,
		"AssocCode" : "2273",
		"OwnerCount" : 21
	},
	{
		"AssocID" : 458,
		"AssocCode" : "2274",
		"OwnerCount" : 14
	},
	{
		"AssocID" : 459,
		"AssocCode" : "2258",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 460,
		"AssocCode" : "2262",
		"OwnerCount" : 315
	},
	{
		"AssocID" : 461,
		"AssocCode" : "2280",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 462,
		"AssocCode" : "2296",
		"OwnerCount" : 81
	},
	{
		"AssocID" : 463,
		"AssocCode" : "1991",
		"OwnerCount" : 96
	},
	{
		"AssocID" : 464,
		"AssocCode" : "2013",
		"OwnerCount" : 130
	},
	{
		"AssocID" : 465,
		"AssocCode" : "1928",
		"OwnerCount" : 177
	},
	{
		"AssocID" : 466,
		"AssocCode" : "1052",
		"OwnerCount" : 162
	},
	{
		"AssocID" : 467,
		"AssocCode" : "1816",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 468,
		"AssocCode" : "453",
		"OwnerCount" : 21
	},
	{
		"AssocID" : 469,
		"AssocCode" : "2148",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 470,
		"AssocCode" : "393",
		"OwnerCount" : 165
	},
	{
		"AssocID" : 471,
		"AssocCode" : "1463",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 472,
		"AssocCode" : "1922",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 473,
		"AssocCode" : "1923",
		"OwnerCount" : 79
	},
	{
		"AssocID" : 474,
		"AssocCode" : "1903",
		"OwnerCount" : 54
	},
	{
		"AssocID" : 475,
		"AssocCode" : "1910",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 476,
		"AssocCode" : "1917",
		"OwnerCount" : 64
	},
	{
		"AssocID" : 477,
		"AssocCode" : "1925",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 478,
		"AssocCode" : "2093",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 479,
		"AssocCode" : "1838",
		"OwnerCount" : 99
	},
	{
		"AssocID" : 480,
		"AssocCode" : "2034",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 481,
		"AssocCode" : "728",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 482,
		"AssocCode" : "1870",
		"OwnerCount" : 103
	},
	{
		"AssocID" : 483,
		"AssocCode" : "1090",
		"OwnerCount" : 118
	},
	{
		"AssocID" : 484,
		"AssocCode" : "1878",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 485,
		"AssocCode" : "1741",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 486,
		"AssocCode" : "214",
		"OwnerCount" : 180
	},
	{
		"AssocID" : 487,
		"AssocCode" : "1762",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 488,
		"AssocCode" : "576",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 489,
		"AssocCode" : "597",
		"OwnerCount" : 53
	},
	{
		"AssocID" : 490,
		"AssocCode" : "840",
		"OwnerCount" : 150
	},
	{
		"AssocID" : 491,
		"AssocCode" : "1085",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 492,
		"AssocCode" : "465",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 493,
		"AssocCode" : "727",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 494,
		"AssocCode" : "2041",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 495,
		"AssocCode" : "1427",
		"OwnerCount" : 139
	},
	{
		"AssocID" : 496,
		"AssocCode" : "1638",
		"OwnerCount" : 66
	},
	{
		"AssocID" : 497,
		"AssocCode" : "723",
		"OwnerCount" : 43
	},
	{
		"AssocID" : 498,
		"AssocCode" : "1960",
		"OwnerCount" : 126
	},
	{
		"AssocID" : 499,
		"AssocCode" : "1511",
		"OwnerCount" : 479
	},
	{
		"AssocID" : 500,
		"AssocCode" : "1721",
		"OwnerCount" : 330
	},
	{
		"AssocID" : 501,
		"AssocCode" : "1067",
		"OwnerCount" : 52
	},
	{
		"AssocID" : 502,
		"AssocCode" : "1940",
		"OwnerCount" : 75
	},
	{
		"AssocID" : 503,
		"AssocCode" : "565",
		"OwnerCount" : 767
	},
	{
		"AssocID" : 504,
		"AssocCode" : "592",
		"OwnerCount" : 250
	},
	{
		"AssocID" : 505,
		"AssocCode" : "513",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 506,
		"AssocCode" : "232",
		"OwnerCount" : 552
	},
	{
		"AssocID" : 507,
		"AssocCode" : "560",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 508,
		"AssocCode" : "1865",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 509,
		"AssocCode" : "1564",
		"OwnerCount" : 220
	},
	{
		"AssocID" : 510,
		"AssocCode" : "1503",
		"OwnerCount" : 151
	},
	{
		"AssocID" : 511,
		"AssocCode" : "1939",
		"OwnerCount" : 54
	},
	{
		"AssocID" : 512,
		"AssocCode" : "277",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 513,
		"AssocCode" : "384",
		"OwnerCount" : 1678
	},
	{
		"AssocID" : 514,
		"AssocCode" : "209",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 515,
		"AssocCode" : "1797",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 516,
		"AssocCode" : "846",
		"OwnerCount" : 57
	},
	{
		"AssocID" : 517,
		"AssocCode" : "1872",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 518,
		"AssocCode" : "1331",
		"OwnerCount" : 36
	},
	{
		"AssocID" : 519,
		"AssocCode" : "1867",
		"OwnerCount" : 115
	},
	{
		"AssocID" : 520,
		"AssocCode" : "1672",
		"OwnerCount" : 2
	},
	{
		"AssocID" : 522,
		"AssocCode" : "864",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 523,
		"AssocCode" : "2123",
		"OwnerCount" : 183
	},
	{
		"AssocID" : 524,
		"AssocCode" : "366",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 525,
		"AssocCode" : "1453",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 526,
		"AssocCode" : "1172",
		"OwnerCount" : 1334
	},
	{
		"AssocID" : 527,
		"AssocCode" : "627",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 528,
		"AssocCode" : "2081",
		"OwnerCount" : 202
	},
	{
		"AssocID" : 529,
		"AssocCode" : "1144",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 530,
		"AssocCode" : "1805",
		"OwnerCount" : 76
	},
	{
		"AssocID" : 531,
		"AssocCode" : "789",
		"OwnerCount" : 14
	},
	{
		"AssocID" : 532,
		"AssocCode" : "1512",
		"OwnerCount" : 228
	},
	{
		"AssocID" : 533,
		"AssocCode" : "1562",
		"OwnerCount" : 173
	},
	{
		"AssocID" : 534,
		"AssocCode" : "2219",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 535,
		"AssocCode" : "2172",
		"OwnerCount" : 81
	},
	{
		"AssocID" : 536,
		"AssocCode" : "2175",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 537,
		"AssocCode" : "2177",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 538,
		"AssocCode" : "2178",
		"OwnerCount" : 2
	},
	{
		"AssocID" : 539,
		"AssocCode" : "2179",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 540,
		"AssocCode" : "2180",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 541,
		"AssocCode" : "2183",
		"OwnerCount" : 78
	},
	{
		"AssocID" : 542,
		"AssocCode" : "2184",
		"OwnerCount" : 38
	},
	{
		"AssocID" : 543,
		"AssocCode" : "2185",
		"OwnerCount" : 28
	},
	{
		"AssocID" : 544,
		"AssocCode" : "2186",
		"OwnerCount" : 66
	},
	{
		"AssocID" : 545,
		"AssocCode" : "2187",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 546,
		"AssocCode" : "2188",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 547,
		"AssocCode" : "2189",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 548,
		"AssocCode" : "2190",
		"OwnerCount" : 21
	},
	{
		"AssocID" : 549,
		"AssocCode" : "2220",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 550,
		"AssocCode" : "2192",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 551,
		"AssocCode" : "2194",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 552,
		"AssocCode" : "2195",
		"OwnerCount" : 4
	},
	{
		"AssocID" : 553,
		"AssocCode" : "2196",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 554,
		"AssocCode" : "2197",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 555,
		"AssocCode" : "2198",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 556,
		"AssocCode" : "2199",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 557,
		"AssocCode" : "2200",
		"OwnerCount" : 240
	},
	{
		"AssocID" : 558,
		"AssocCode" : "2202",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 559,
		"AssocCode" : "2204",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 560,
		"AssocCode" : "1971",
		"OwnerCount" : 10
	},
	{
		"AssocID" : 561,
		"AssocCode" : "585",
		"OwnerCount" : 49
	},
	{
		"AssocID" : 562,
		"AssocCode" : "638",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 563,
		"AssocCode" : "503",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 564,
		"AssocCode" : "380",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 565,
		"AssocCode" : "582",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 566,
		"AssocCode" : "333",
		"OwnerCount" : 4
	},
	{
		"AssocID" : 567,
		"AssocCode" : "538",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 568,
		"AssocCode" : "1859",
		"OwnerCount" : 303
	},
	{
		"AssocID" : 569,
		"AssocCode" : "2061",
		"OwnerCount" : 38
	},
	{
		"AssocID" : 570,
		"AssocCode" : "518",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 571,
		"AssocCode" : "813",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 572,
		"AssocCode" : "1261",
		"OwnerCount" : 102
	},
	{
		"AssocID" : 573,
		"AssocCode" : "1676",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 574,
		"AssocCode" : "2151",
		"OwnerCount" : 107
	},
	{
		"AssocID" : 575,
		"AssocCode" : "1139",
		"OwnerCount" : 44
	},
	{
		"AssocID" : 576,
		"AssocCode" : "1140",
		"OwnerCount" : 66
	},
	{
		"AssocID" : 577,
		"AssocCode" : "1200",
		"OwnerCount" : 141
	},
	{
		"AssocID" : 578,
		"AssocCode" : "1220",
		"OwnerCount" : 206
	},
	{
		"AssocID" : 579,
		"AssocCode" : "1327",
		"OwnerCount" : 132
	},
	{
		"AssocID" : 580,
		"AssocCode" : "1448",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 581,
		"AssocCode" : "1592",
		"OwnerCount" : 87
	},
	{
		"AssocID" : 582,
		"AssocCode" : "1606",
		"OwnerCount" : 139
	},
	{
		"AssocID" : 583,
		"AssocCode" : "1772",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 584,
		"AssocCode" : "1405",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 585,
		"AssocCode" : "451",
		"OwnerCount" : 116
	},
	{
		"AssocID" : 586,
		"AssocCode" : "2161",
		"OwnerCount" : 116
	},
	{
		"AssocID" : 587,
		"AssocCode" : "1158",
		"OwnerCount" : 120
	},
	{
		"AssocID" : 588,
		"AssocCode" : "2017",
		"OwnerCount" : 174
	},
	{
		"AssocID" : 589,
		"AssocCode" : "2082",
		"OwnerCount" : 431
	},
	{
		"AssocID" : 590,
		"AssocCode" : "1818",
		"OwnerCount" : 167
	},
	{
		"AssocID" : 591,
		"AssocCode" : "2038",
		"OwnerCount" : 124
	},
	{
		"AssocID" : 592,
		"AssocCode" : "884",
		"OwnerCount" : 346
	},
	{
		"AssocID" : 593,
		"AssocCode" : "1888",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 594,
		"AssocCode" : "2223",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 595,
		"AssocCode" : "1022",
		"OwnerCount" : 140
	},
	{
		"AssocID" : 596,
		"AssocCode" : "1312",
		"OwnerCount" : 170
	},
	{
		"AssocID" : 597,
		"AssocCode" : "1776",
		"OwnerCount" : 7
	},
	{
		"AssocID" : 598,
		"AssocCode" : "2086",
		"OwnerCount" : 201
	},
	{
		"AssocID" : 599,
		"AssocCode" : "850",
		"OwnerCount" : 49
	},
	{
		"AssocID" : 600,
		"AssocCode" : "1808",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 601,
		"AssocCode" : "2236",
		"OwnerCount" : 134
	},
	{
		"AssocID" : 602,
		"AssocCode" : "2278",
		"OwnerCount" : 306
	},
	{
		"AssocID" : 603,
		"AssocCode" : "2304",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 604,
		"AssocCode" : "2266",
		"OwnerCount" : 97
	},
	{
		"AssocID" : 605,
		"AssocCode" : "2284",
		"OwnerCount" : 137
	},
	{
		"AssocID" : 606,
		"AssocCode" : "507",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 607,
		"AssocCode" : "1573",
		"OwnerCount" : 190
	},
	{
		"AssocID" : 608,
		"AssocCode" : "564",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 609,
		"AssocCode" : "383",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 610,
		"AssocCode" : "346",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 611,
		"AssocCode" : "1746",
		"OwnerCount" : 131
	},
	{
		"AssocID" : 612,
		"AssocCode" : "1786",
		"OwnerCount" : 168
	},
	{
		"AssocID" : 613,
		"AssocCode" : "1388",
		"OwnerCount" : 74
	},
	{
		"AssocID" : 614,
		"AssocCode" : "1554",
		"OwnerCount" : 65
	},
	{
		"AssocID" : 615,
		"AssocCode" : "1647",
		"OwnerCount" : 83
	},
	{
		"AssocID" : 616,
		"AssocCode" : "1640",
		"OwnerCount" : 108
	},
	{
		"AssocID" : 617,
		"AssocCode" : "1543",
		"OwnerCount" : 77
	},
	{
		"AssocID" : 618,
		"AssocCode" : "1545",
		"OwnerCount" : 121
	},
	{
		"AssocID" : 619,
		"AssocCode" : "1536",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 620,
		"AssocCode" : "1537",
		"OwnerCount" : 451
	},
	{
		"AssocID" : 621,
		"AssocCode" : "1551",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 622,
		"AssocCode" : "1556",
		"OwnerCount" : 62
	},
	{
		"AssocID" : 623,
		"AssocCode" : "347",
		"OwnerCount" : 192
	},
	{
		"AssocID" : 624,
		"AssocCode" : "570",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 625,
		"AssocCode" : "839",
		"OwnerCount" : 54
	},
	{
		"AssocID" : 626,
		"AssocCode" : "2015",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 627,
		"AssocCode" : "734",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 628,
		"AssocCode" : "1132",
		"OwnerCount" : 49
	},
	{
		"AssocID" : 629,
		"AssocCode" : "2120",
		"OwnerCount" : 81
	},
	{
		"AssocID" : 630,
		"AssocCode" : "210",
		"OwnerCount" : 52
	},
	{
		"AssocID" : 631,
		"AssocCode" : "2044",
		"OwnerCount" : 49
	},
	{
		"AssocID" : 632,
		"AssocCode" : "1472",
		"OwnerCount" : 67
	},
	{
		"AssocID" : 633,
		"AssocCode" : "1458",
		"OwnerCount" : 226
	},
	{
		"AssocID" : 634,
		"AssocCode" : "777",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 635,
		"AssocCode" : "1377",
		"OwnerCount" : 120
	},
	{
		"AssocID" : 636,
		"AssocCode" : "1513",
		"OwnerCount" : 10
	},
	{
		"AssocID" : 637,
		"AssocCode" : "1678",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 638,
		"AssocCode" : "408",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 639,
		"AssocCode" : "852",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 640,
		"AssocCode" : "814",
		"OwnerCount" : 111
	},
	{
		"AssocID" : 641,
		"AssocCode" : "883",
		"OwnerCount" : 131
	},
	{
		"AssocID" : 642,
		"AssocCode" : "1417",
		"OwnerCount" : 243
	},
	{
		"AssocID" : 643,
		"AssocCode" : "413",
		"OwnerCount" : 77
	},
	{
		"AssocID" : 644,
		"AssocCode" : "986",
		"OwnerCount" : 516
	},
	{
		"AssocID" : 645,
		"AssocCode" : "1169",
		"OwnerCount" : 190
	},
	{
		"AssocID" : 646,
		"AssocCode" : "2150",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 647,
		"AssocCode" : "2040",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 648,
		"AssocCode" : "235",
		"OwnerCount" : 59
	},
	{
		"AssocID" : 649,
		"AssocCode" : "2164",
		"OwnerCount" : 181
	},
	{
		"AssocID" : 650,
		"AssocCode" : "1108",
		"OwnerCount" : 284
	},
	{
		"AssocID" : 651,
		"AssocCode" : "1600",
		"OwnerCount" : 234
	},
	{
		"AssocID" : 652,
		"AssocCode" : "2106",
		"OwnerCount" : 229
	},
	{
		"AssocID" : 653,
		"AssocCode" : "1256",
		"OwnerCount" : 28
	},
	{
		"AssocID" : 654,
		"AssocCode" : "1542",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 655,
		"AssocCode" : "265",
		"OwnerCount" : 75
	},
	{
		"AssocID" : 656,
		"AssocCode" : "1334",
		"OwnerCount" : 114
	},
	{
		"AssocID" : 657,
		"AssocCode" : "1873",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 658,
		"AssocCode" : "526",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 659,
		"AssocCode" : "1390",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 660,
		"AssocCode" : "699",
		"OwnerCount" : 188
	},
	{
		"AssocID" : 661,
		"AssocCode" : "1080",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 662,
		"AssocCode" : "1143",
		"OwnerCount" : 118
	},
	{
		"AssocID" : 663,
		"AssocCode" : "1088",
		"OwnerCount" : 2
	},
	{
		"AssocID" : 664,
		"AssocCode" : "1338",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 665,
		"AssocCode" : "207",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 666,
		"AssocCode" : "1591",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 667,
		"AssocCode" : "1378",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 668,
		"AssocCode" : "1211",
		"OwnerCount" : 146
	},
	{
		"AssocID" : 669,
		"AssocCode" : "1317",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 670,
		"AssocCode" : "1277",
		"OwnerCount" : 137
	},
	{
		"AssocID" : 671,
		"AssocCode" : "2088",
		"OwnerCount" : 21
	},
	{
		"AssocID" : 672,
		"AssocCode" : "1858",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 673,
		"AssocCode" : "2162",
		"OwnerCount" : 52
	},
	{
		"AssocID" : 674,
		"AssocCode" : "1681",
		"OwnerCount" : 132
	},
	{
		"AssocID" : 675,
		"AssocCode" : "2031",
		"OwnerCount" : 224
	},
	{
		"AssocID" : 676,
		"AssocCode" : "2085",
		"OwnerCount" : 215
	},
	{
		"AssocID" : 677,
		"AssocCode" : "1996",
		"OwnerCount" : 157
	},
	{
		"AssocID" : 678,
		"AssocCode" : "531",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 679,
		"AssocCode" : "1868",
		"OwnerCount" : 124
	},
	{
		"AssocID" : 680,
		"AssocCode" : "1806",
		"OwnerCount" : 78
	},
	{
		"AssocID" : 681,
		"AssocCode" : "1657",
		"OwnerCount" : 126
	},
	{
		"AssocID" : 682,
		"AssocCode" : "1977",
		"OwnerCount" : 89
	},
	{
		"AssocID" : 684,
		"AssocCode" : "2124",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 685,
		"AssocCode" : "1555",
		"OwnerCount" : 116
	},
	{
		"AssocID" : 686,
		"AssocCode" : "1834",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 687,
		"AssocCode" : "2136",
		"OwnerCount" : 144
	},
	{
		"AssocID" : 688,
		"AssocCode" : "1882",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 689,
		"AssocCode" : "1804",
		"OwnerCount" : 196
	},
	{
		"AssocID" : 690,
		"AssocCode" : "2168",
		"OwnerCount" : 128
	},
	{
		"AssocID" : 691,
		"AssocCode" : "2207",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 692,
		"AssocCode" : "1785",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 693,
		"AssocCode" : "1944",
		"OwnerCount" : 235
	},
	{
		"AssocID" : 694,
		"AssocCode" : "1006",
		"OwnerCount" : 248
	},
	{
		"AssocID" : 695,
		"AssocCode" : "1793",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 696,
		"AssocCode" : "1896",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 697,
		"AssocCode" : "1897",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 698,
		"AssocCode" : "1901",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 699,
		"AssocCode" : "1902",
		"OwnerCount" : 151
	},
	{
		"AssocID" : 700,
		"AssocCode" : "1915",
		"OwnerCount" : 7
	},
	{
		"AssocID" : 701,
		"AssocCode" : "1920",
		"OwnerCount" : 76
	},
	{
		"AssocID" : 702,
		"AssocCode" : "1444",
		"OwnerCount" : 89
	},
	{
		"AssocID" : 703,
		"AssocCode" : "826",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 704,
		"AssocCode" : "751",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 705,
		"AssocCode" : "769",
		"OwnerCount" : 64
	},
	{
		"AssocID" : 706,
		"AssocCode" : "2166",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 707,
		"AssocCode" : "256",
		"OwnerCount" : 75
	},
	{
		"AssocID" : 708,
		"AssocCode" : "957",
		"OwnerCount" : 83
	},
	{
		"AssocID" : 709,
		"AssocCode" : "1893",
		"OwnerCount" : 97
	},
	{
		"AssocID" : 710,
		"AssocCode" : "242",
		"OwnerCount" : 67
	},
	{
		"AssocID" : 711,
		"AssocCode" : "276",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 712,
		"AssocCode" : "1828",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 713,
		"AssocCode" : "2155",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 714,
		"AssocCode" : "1447",
		"OwnerCount" : 679
	},
	{
		"AssocID" : 715,
		"AssocCode" : "1595",
		"OwnerCount" : 69
	},
	{
		"AssocID" : 716,
		"AssocCode" : "1864",
		"OwnerCount" : 113
	},
	{
		"AssocID" : 717,
		"AssocCode" : "1362",
		"OwnerCount" : 1273
	},
	{
		"AssocID" : 718,
		"AssocCode" : "1586",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 719,
		"AssocCode" : "1622",
		"OwnerCount" : 186
	},
	{
		"AssocID" : 720,
		"AssocCode" : "1367",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 721,
		"AssocCode" : "1419",
		"OwnerCount" : 292
	},
	{
		"AssocID" : 722,
		"AssocCode" : "1642",
		"OwnerCount" : 194
	},
	{
		"AssocID" : 723,
		"AssocCode" : "1217",
		"OwnerCount" : 193
	},
	{
		"AssocID" : 724,
		"AssocCode" : "1219",
		"OwnerCount" : 1290
	},
	{
		"AssocID" : 726,
		"AssocCode" : "1970",
		"OwnerCount" : 2821
	},
	{
		"AssocID" : 727,
		"AssocCode" : "670",
		"OwnerCount" : 183
	},
	{
		"AssocID" : 728,
		"AssocCode" : "869",
		"OwnerCount" : 165
	},
	{
		"AssocID" : 729,
		"AssocCode" : "1550",
		"OwnerCount" : 254
	},
	{
		"AssocID" : 730,
		"AssocCode" : "958",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 731,
		"AssocCode" : "932",
		"OwnerCount" : 117
	},
	{
		"AssocID" : 732,
		"AssocCode" : "369",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 733,
		"AssocCode" : "1737",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 734,
		"AssocCode" : "1019",
		"OwnerCount" : 341
	},
	{
		"AssocID" : 735,
		"AssocCode" : "1064",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 736,
		"AssocCode" : "2073",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 737,
		"AssocCode" : "2098",
		"OwnerCount" : 51
	},
	{
		"AssocID" : 738,
		"AssocCode" : "2099",
		"OwnerCount" : 43
	},
	{
		"AssocID" : 739,
		"AssocCode" : "2108",
		"OwnerCount" : 268
	},
	{
		"AssocID" : 740,
		"AssocCode" : "2116",
		"OwnerCount" : 37
	},
	{
		"AssocID" : 741,
		"AssocCode" : "2122",
		"OwnerCount" : 147
	},
	{
		"AssocID" : 742,
		"AssocCode" : "2049",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 743,
		"AssocCode" : "2232",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 744,
		"AssocCode" : "2267",
		"OwnerCount" : 865
	},
	{
		"AssocID" : 745,
		"AssocCode" : "2307",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 746,
		"AssocCode" : "1441",
		"OwnerCount" : 23
	},
	{
		"AssocID" : 747,
		"AssocCode" : "1035",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 748,
		"AssocCode" : "967",
		"OwnerCount" : 129
	},
	{
		"AssocID" : 749,
		"AssocCode" : "1151",
		"OwnerCount" : 59
	},
	{
		"AssocID" : 750,
		"AssocCode" : "1041",
		"OwnerCount" : 83
	},
	{
		"AssocID" : 751,
		"AssocCode" : "1135",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 752,
		"AssocCode" : "472",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 753,
		"AssocCode" : "285",
		"OwnerCount" : 67
	},
	{
		"AssocID" : 754,
		"AssocCode" : "1173",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 755,
		"AssocCode" : "1810",
		"OwnerCount" : 1144
	},
	{
		"AssocID" : 756,
		"AssocCode" : "1347",
		"OwnerCount" : 171
	},
	{
		"AssocID" : 757,
		"AssocCode" : "1373",
		"OwnerCount" : 112
	},
	{
		"AssocID" : 758,
		"AssocCode" : "1329",
		"OwnerCount" : 137
	},
	{
		"AssocID" : 759,
		"AssocCode" : "833",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 760,
		"AssocCode" : "1078",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 761,
		"AssocCode" : "2024",
		"OwnerCount" : 119
	},
	{
		"AssocID" : 762,
		"AssocCode" : "1973",
		"OwnerCount" : 137
	},
	{
		"AssocID" : 763,
		"AssocCode" : "1279",
		"OwnerCount" : 191
	},
	{
		"AssocID" : 764,
		"AssocCode" : "1961",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 765,
		"AssocCode" : "992",
		"OwnerCount" : 163
	},
	{
		"AssocID" : 766,
		"AssocCode" : "228",
		"OwnerCount" : 98
	},
	{
		"AssocID" : 767,
		"AssocCode" : "253",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 768,
		"AssocCode" : "2111",
		"OwnerCount" : 69
	},
	{
		"AssocID" : 769,
		"AssocCode" : "1428",
		"OwnerCount" : 151
	},
	{
		"AssocID" : 770,
		"AssocCode" : "1895",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 771,
		"AssocCode" : "1898",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 772,
		"AssocCode" : "1906",
		"OwnerCount" : 59
	},
	{
		"AssocID" : 773,
		"AssocCode" : "1924",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 774,
		"AssocCode" : "2065",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 775,
		"AssocCode" : "1050",
		"OwnerCount" : 2138
	},
	{
		"AssocID" : 776,
		"AssocCode" : "2316",
		"OwnerCount" : 87
	},
	{
		"AssocID" : 777,
		"AssocCode" : "1296",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 778,
		"AssocCode" : "1408",
		"OwnerCount" : 59
	},
	{
		"AssocID" : 779,
		"AssocCode" : "1409",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 780,
		"AssocCode" : "1770",
		"OwnerCount" : 315
	},
	{
		"AssocID" : 781,
		"AssocCode" : "2042",
		"OwnerCount" : 213
	},
	{
		"AssocID" : 782,
		"AssocCode" : "782",
		"OwnerCount" : 1033
	},
	{
		"AssocID" : 783,
		"AssocCode" : "1752",
		"OwnerCount" : 186
	},
	{
		"AssocID" : 784,
		"AssocCode" : "1482",
		"OwnerCount" : 400
	},
	{
		"AssocID" : 785,
		"AssocCode" : "2063",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 786,
		"AssocCode" : "2126",
		"OwnerCount" : 347
	},
	{
		"AssocID" : 787,
		"AssocCode" : "2212",
		"OwnerCount" : 130
	},
	{
		"AssocID" : 788,
		"AssocCode" : "2101",
		"OwnerCount" : 119
	},
	{
		"AssocID" : 789,
		"AssocCode" : "1637",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 790,
		"AssocCode" : "229",
		"OwnerCount" : 164
	},
	{
		"AssocID" : 791,
		"AssocCode" : "1541",
		"OwnerCount" : 51
	},
	{
		"AssocID" : 792,
		"AssocCode" : "1561",
		"OwnerCount" : 4
	},
	{
		"AssocID" : 793,
		"AssocCode" : "1768",
		"OwnerCount" : 37
	},
	{
		"AssocID" : 794,
		"AssocCode" : "1123",
		"OwnerCount" : 57
	},
	{
		"AssocID" : 795,
		"AssocCode" : "1436",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 796,
		"AssocCode" : "1824",
		"OwnerCount" : 108
	},
	{
		"AssocID" : 797,
		"AssocCode" : "471",
		"OwnerCount" : 78
	},
	{
		"AssocID" : 798,
		"AssocCode" : "485",
		"OwnerCount" : 74
	},
	{
		"AssocID" : 799,
		"AssocCode" : "1658",
		"OwnerCount" : 28
	},
	{
		"AssocID" : 800,
		"AssocCode" : "1514",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 801,
		"AssocCode" : "1621",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 802,
		"AssocCode" : "1617",
		"OwnerCount" : 89
	},
	{
		"AssocID" : 803,
		"AssocCode" : "1761",
		"OwnerCount" : 61
	},
	{
		"AssocID" : 804,
		"AssocCode" : "1177",
		"OwnerCount" : 145
	},
	{
		"AssocID" : 805,
		"AssocCode" : "1646",
		"OwnerCount" : 188
	},
	{
		"AssocID" : 806,
		"AssocCode" : "1885",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 807,
		"AssocCode" : "2251",
		"OwnerCount" : 328
	},
	{
		"AssocID" : 808,
		"AssocCode" : "2256",
		"OwnerCount" : 245
	},
	{
		"AssocID" : 809,
		"AssocCode" : "2272",
		"OwnerCount" : 291
	},
	{
		"AssocID" : 810,
		"AssocCode" : "2295",
		"OwnerCount" : 94
	},
	{
		"AssocID" : 811,
		"AssocCode" : "2233",
		"OwnerCount" : 178
	},
	{
		"AssocID" : 812,
		"AssocCode" : "2237",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 813,
		"AssocCode" : "2241",
		"OwnerCount" : 38
	},
	{
		"AssocID" : 814,
		"AssocCode" : "2254",
		"OwnerCount" : 36
	},
	{
		"AssocID" : 815,
		"AssocCode" : "2269",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 816,
		"AssocCode" : "2299",
		"OwnerCount" : 43
	},
	{
		"AssocID" : 817,
		"AssocCode" : "1597",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 818,
		"AssocCode" : "2147",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 819,
		"AssocCode" : "2149",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 820,
		"AssocCode" : "1863",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 821,
		"AssocCode" : "281",
		"OwnerCount" : 244
	},
	{
		"AssocID" : 822,
		"AssocCode" : "2078",
		"OwnerCount" : 217
	},
	{
		"AssocID" : 823,
		"AssocCode" : "2090",
		"OwnerCount" : 272
	},
	{
		"AssocID" : 824,
		"AssocCode" : "1021",
		"OwnerCount" : 104
	},
	{
		"AssocID" : 825,
		"AssocCode" : "1959",
		"OwnerCount" : 123
	},
	{
		"AssocID" : 826,
		"AssocCode" : "1563",
		"OwnerCount" : 31
	},
	{
		"AssocID" : 827,
		"AssocCode" : "1791",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 828,
		"AssocCode" : "1572",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 829,
		"AssocCode" : "1578",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 830,
		"AssocCode" : "1579",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 831,
		"AssocCode" : "2138",
		"OwnerCount" : 138
	},
	{
		"AssocID" : 832,
		"AssocCode" : "1829",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 833,
		"AssocCode" : "851",
		"OwnerCount" : 38
	},
	{
		"AssocID" : 834,
		"AssocCode" : "2105",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 835,
		"AssocCode" : "286",
		"OwnerCount" : 200
	},
	{
		"AssocID" : 836,
		"AssocCode" : "2215",
		"OwnerCount" : 88
	},
	{
		"AssocID" : 837,
		"AssocCode" : "1005",
		"OwnerCount" : 375
	},
	{
		"AssocID" : 838,
		"AssocCode" : "2118",
		"OwnerCount" : 178
	},
	{
		"AssocID" : 839,
		"AssocCode" : "2087",
		"OwnerCount" : 86
	},
	{
		"AssocID" : 840,
		"AssocCode" : "1324",
		"OwnerCount" : 144
	},
	{
		"AssocID" : 841,
		"AssocCode" : "2076",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 842,
		"AssocCode" : "1450",
		"OwnerCount" : 54
	},
	{
		"AssocID" : 843,
		"AssocCode" : "468",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 844,
		"AssocCode" : "1209",
		"OwnerCount" : 102
	},
	{
		"AssocID" : 845,
		"AssocCode" : "1777",
		"OwnerCount" : 206
	},
	{
		"AssocID" : 846,
		"AssocCode" : "1833",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 847,
		"AssocCode" : "2084",
		"OwnerCount" : 67
	},
	{
		"AssocID" : 848,
		"AssocCode" : "2107",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 849,
		"AssocCode" : "1214",
		"OwnerCount" : 1410
	},
	{
		"AssocID" : 850,
		"AssocCode" : "1694",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 851,
		"AssocCode" : "1698",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 852,
		"AssocCode" : "1700",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 853,
		"AssocCode" : "2152",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 854,
		"AssocCode" : "1983",
		"OwnerCount" : 4
	},
	{
		"AssocID" : 855,
		"AssocCode" : "2020",
		"OwnerCount" : 172
	},
	{
		"AssocID" : 856,
		"AssocCode" : "1989",
		"OwnerCount" : 445
	},
	{
		"AssocID" : 857,
		"AssocCode" : "2074",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 858,
		"AssocCode" : "1071",
		"OwnerCount" : 1173
	},
	{
		"AssocID" : 859,
		"AssocCode" : "2089",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 860,
		"AssocCode" : "985",
		"OwnerCount" : 289
	},
	{
		"AssocID" : 861,
		"AssocCode" : "719",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 862,
		"AssocCode" : "1529",
		"OwnerCount" : 121
	},
	{
		"AssocID" : 863,
		"AssocCode" : "1002",
		"OwnerCount" : 234
	},
	{
		"AssocID" : 864,
		"AssocCode" : "367",
		"OwnerCount" : 129
	},
	{
		"AssocID" : 865,
		"AssocCode" : "1722",
		"OwnerCount" : 685
	},
	{
		"AssocID" : 866,
		"AssocCode" : "970",
		"OwnerCount" : 155
	},
	{
		"AssocID" : 867,
		"AssocCode" : "290",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 868,
		"AssocCode" : "1742",
		"OwnerCount" : 185
	},
	{
		"AssocID" : 869,
		"AssocCode" : "1257",
		"OwnerCount" : 43
	},
	{
		"AssocID" : 870,
		"AssocCode" : "362",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 871,
		"AssocCode" : "944",
		"OwnerCount" : 181
	},
	{
		"AssocID" : 872,
		"AssocCode" : "955",
		"OwnerCount" : 154
	},
	{
		"AssocID" : 873,
		"AssocCode" : "2021",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 874,
		"AssocCode" : "1083",
		"OwnerCount" : 229
	},
	{
		"AssocID" : 875,
		"AssocCode" : "206",
		"OwnerCount" : 187
	},
	{
		"AssocID" : 876,
		"AssocCode" : "1259",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 877,
		"AssocCode" : "1114",
		"OwnerCount" : 148
	},
	{
		"AssocID" : 878,
		"AssocCode" : "489",
		"OwnerCount" : 105
	},
	{
		"AssocID" : 879,
		"AssocCode" : "898",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 880,
		"AssocCode" : "899",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 881,
		"AssocCode" : "1877",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 882,
		"AssocCode" : "1426",
		"OwnerCount" : 66
	},
	{
		"AssocID" : 883,
		"AssocCode" : "2121",
		"OwnerCount" : 149
	},
	{
		"AssocID" : 884,
		"AssocCode" : "1883",
		"OwnerCount" : 195
	},
	{
		"AssocID" : 885,
		"AssocCode" : "2174",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 886,
		"AssocCode" : "2176",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 887,
		"AssocCode" : "2182",
		"OwnerCount" : 64
	},
	{
		"AssocID" : 888,
		"AssocCode" : "2193",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 889,
		"AssocCode" : "1849",
		"OwnerCount" : 377
	},
	{
		"AssocID" : 890,
		"AssocCode" : "1998",
		"OwnerCount" : 116
	},
	{
		"AssocID" : 891,
		"AssocCode" : "2156",
		"OwnerCount" : 456
	},
	{
		"AssocID" : 892,
		"AssocCode" : "2169",
		"OwnerCount" : 123
	},
	{
		"AssocID" : 893,
		"AssocCode" : "2170",
		"OwnerCount" : 23
	},
	{
		"AssocID" : 894,
		"AssocCode" : "1070",
		"OwnerCount" : 310
	},
	{
		"AssocID" : 895,
		"AssocCode" : "1208",
		"OwnerCount" : 106
	},
	{
		"AssocID" : 896,
		"AssocCode" : "1509",
		"OwnerCount" : 314
	},
	{
		"AssocID" : 897,
		"AssocCode" : "1628",
		"OwnerCount" : 160
	},
	{
		"AssocID" : 898,
		"AssocCode" : "273",
		"OwnerCount" : 226
	},
	{
		"AssocID" : 899,
		"AssocCode" : "758",
		"OwnerCount" : 300
	},
	{
		"AssocID" : 900,
		"AssocCode" : "1999",
		"OwnerCount" : 421
	},
	{
		"AssocID" : 901,
		"AssocCode" : "2068",
		"OwnerCount" : 61
	},
	{
		"AssocID" : 902,
		"AssocCode" : "660",
		"OwnerCount" : 240
	},
	{
		"AssocID" : 903,
		"AssocCode" : "1496",
		"OwnerCount" : 338
	},
	{
		"AssocID" : 904,
		"AssocCode" : "721",
		"OwnerCount" : 139
	},
	{
		"AssocID" : 905,
		"AssocCode" : "930",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 906,
		"AssocCode" : "1843",
		"OwnerCount" : 201
	},
	{
		"AssocID" : 907,
		"AssocCode" : "1060",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 908,
		"AssocCode" : "1549",
		"OwnerCount" : 114
	},
	{
		"AssocID" : 909,
		"AssocCode" : "929",
		"OwnerCount" : 10
	},
	{
		"AssocID" : 910,
		"AssocCode" : "1724",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 911,
		"AssocCode" : "437",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 912,
		"AssocCode" : "1098",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 913,
		"AssocCode" : "881",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 914,
		"AssocCode" : "464",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 915,
		"AssocCode" : "456",
		"OwnerCount" : 44
	},
	{
		"AssocID" : 916,
		"AssocCode" : "712",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 917,
		"AssocCode" : "1425",
		"OwnerCount" : 473
	},
	{
		"AssocID" : 918,
		"AssocCode" : "1792",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 919,
		"AssocCode" : "2064",
		"OwnerCount" : 64
	},
	{
		"AssocID" : 920,
		"AssocCode" : "548",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 921,
		"AssocCode" : "2226",
		"OwnerCount" : 10
	},
	{
		"AssocID" : 922,
		"AssocCode" : "231",
		"OwnerCount" : 6
	},
	{
		"AssocID" : 923,
		"AssocCode" : "329",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 924,
		"AssocCode" : "1268",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 925,
		"AssocCode" : "754",
		"OwnerCount" : 53
	},
	{
		"AssocID" : 926,
		"AssocCode" : "1942",
		"OwnerCount" : 135
	},
	{
		"AssocID" : 927,
		"AssocCode" : "1582",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 928,
		"AssocCode" : "1210",
		"OwnerCount" : 157
	},
	{
		"AssocID" : 929,
		"AssocCode" : "861",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 930,
		"AssocCode" : "891",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 931,
		"AssocCode" : "1484",
		"OwnerCount" : 51
	},
	{
		"AssocID" : 932,
		"AssocCode" : "1627",
		"OwnerCount" : 319
	},
	{
		"AssocID" : 933,
		"AssocCode" : "258",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 934,
		"AssocCode" : "1255",
		"OwnerCount" : 452
	},
	{
		"AssocID" : 935,
		"AssocCode" : "1350",
		"OwnerCount" : 448
	},
	{
		"AssocID" : 936,
		"AssocCode" : "1351",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 937,
		"AssocCode" : "1662",
		"OwnerCount" : 104
	},
	{
		"AssocID" : 938,
		"AssocCode" : "1341",
		"OwnerCount" : 108
	},
	{
		"AssocID" : 939,
		"AssocCode" : "1343",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 940,
		"AssocCode" : "1639",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 941,
		"AssocCode" : "1876",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 942,
		"AssocCode" : "925",
		"OwnerCount" : 7
	},
	{
		"AssocID" : 943,
		"AssocCode" : "1645",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 944,
		"AssocCode" : "948",
		"OwnerCount" : 28
	},
	{
		"AssocID" : 945,
		"AssocCode" : "1811",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 946,
		"AssocCode" : "1830",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 947,
		"AssocCode" : "1854",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 949,
		"AssocCode" : "1954",
		"OwnerCount" : 970
	},
	{
		"AssocID" : 950,
		"AssocCode" : "476",
		"OwnerCount" : 130
	},
	{
		"AssocID" : 951,
		"AssocCode" : "477",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 952,
		"AssocCode" : "1559",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 953,
		"AssocCode" : "1938",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 954,
		"AssocCode" : "1945",
		"OwnerCount" : 104
	},
	{
		"AssocID" : 955,
		"AssocCode" : "2115",
		"OwnerCount" : 222
	},
	{
		"AssocID" : 956,
		"AssocCode" : "1429",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 957,
		"AssocCode" : "1900",
		"OwnerCount" : 95
	},
	{
		"AssocID" : 958,
		"AssocCode" : "1911",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 959,
		"AssocCode" : "1918",
		"OwnerCount" : 43
	},
	{
		"AssocID" : 960,
		"AssocCode" : "2025",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 961,
		"AssocCode" : "2113",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 962,
		"AssocCode" : "293",
		"OwnerCount" : 351
	},
	{
		"AssocID" : 963,
		"AssocCode" : "1727",
		"OwnerCount" : 101
	},
	{
		"AssocID" : 964,
		"AssocCode" : "1755",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 965,
		"AssocCode" : "1010",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 966,
		"AssocCode" : "1835",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 967,
		"AssocCode" : "1861",
		"OwnerCount" : 216
	},
	{
		"AssocID" : 968,
		"AssocCode" : "1941",
		"OwnerCount" : 86
	},
	{
		"AssocID" : 969,
		"AssocCode" : "953",
		"OwnerCount" : 105
	},
	{
		"AssocID" : 970,
		"AssocCode" : "1533",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 971,
		"AssocCode" : "998",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 972,
		"AssocCode" : "945",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 973,
		"AssocCode" : "275",
		"OwnerCount" : 105
	},
	{
		"AssocID" : 974,
		"AssocCode" : "542",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 975,
		"AssocCode" : "2225",
		"OwnerCount" : 261
	},
	{
		"AssocID" : 976,
		"AssocCode" : "1185",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 977,
		"AssocCode" : "1415",
		"OwnerCount" : 64
	},
	{
		"AssocID" : 978,
		"AssocCode" : "587",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 979,
		"AssocCode" : "1029",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 980,
		"AssocCode" : "1460",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 981,
		"AssocCode" : "1519",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 982,
		"AssocCode" : "1874",
		"OwnerCount" : 214
	},
	{
		"AssocID" : 983,
		"AssocCode" : "1943",
		"OwnerCount" : 64
	},
	{
		"AssocID" : 984,
		"AssocCode" : "1538",
		"OwnerCount" : 77
	},
	{
		"AssocID" : 985,
		"AssocCode" : "1534",
		"OwnerCount" : 317
	},
	{
		"AssocID" : 986,
		"AssocCode" : "1668",
		"OwnerCount" : 155
	},
	{
		"AssocID" : 987,
		"AssocCode" : "1887",
		"OwnerCount" : 1825
	},
	{
		"AssocID" : 988,
		"AssocCode" : "1180",
		"OwnerCount" : 398
	},
	{
		"AssocID" : 989,
		"AssocCode" : "1389",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 990,
		"AssocCode" : "1316",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 991,
		"AssocCode" : "599",
		"OwnerCount" : 102
	},
	{
		"AssocID" : 992,
		"AssocCode" : "1624",
		"OwnerCount" : 85
	},
	{
		"AssocID" : 993,
		"AssocCode" : "1395",
		"OwnerCount" : 122
	},
	{
		"AssocID" : 994,
		"AssocCode" : "458",
		"OwnerCount" : 54
	},
	{
		"AssocID" : 995,
		"AssocCode" : "681",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 996,
		"AssocCode" : "1760",
		"OwnerCount" : 198
	},
	{
		"AssocID" : 997,
		"AssocCode" : "1423",
		"OwnerCount" : 78
	},
	{
		"AssocID" : 998,
		"AssocCode" : "1836",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 999,
		"AssocCode" : "1871",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 1000,
		"AssocCode" : "1462",
		"OwnerCount" : 52
	},
	{
		"AssocID" : 1001,
		"AssocCode" : "1840",
		"OwnerCount" : 799
	},
	{
		"AssocID" : 1002,
		"AssocCode" : "1686",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 1003,
		"AssocCode" : "1699",
		"OwnerCount" : 21
	},
	{
		"AssocID" : 1005,
		"AssocCode" : "1845",
		"OwnerCount" : 75
	},
	{
		"AssocID" : 1006,
		"AssocCode" : "1711",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 1007,
		"AssocCode" : "1714",
		"OwnerCount" : 10
	},
	{
		"AssocID" : 1008,
		"AssocCode" : "1796",
		"OwnerCount" : 88
	},
	{
		"AssocID" : 1009,
		"AssocCode" : "1948",
		"OwnerCount" : 362
	},
	{
		"AssocID" : 1010,
		"AssocCode" : "1987",
		"OwnerCount" : 359
	},
	{
		"AssocID" : 1011,
		"AssocCode" : "2043",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 1012,
		"AssocCode" : "2102",
		"OwnerCount" : 304
	},
	{
		"AssocID" : 1013,
		"AssocCode" : "1165",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 1014,
		"AssocCode" : "2163",
		"OwnerCount" : 200
	},
	{
		"AssocID" : 1015,
		"AssocCode" : "1023",
		"OwnerCount" : 51
	},
	{
		"AssocID" : 1016,
		"AssocCode" : "1726",
		"OwnerCount" : 193
	},
	{
		"AssocID" : 1017,
		"AssocCode" : "2048",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 1018,
		"AssocCode" : "2050",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 1019,
		"AssocCode" : "2072",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 1020,
		"AssocCode" : "2075",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 1021,
		"AssocCode" : "1875",
		"OwnerCount" : 180
	},
	{
		"AssocID" : 1022,
		"AssocCode" : "2134",
		"OwnerCount" : 890
	},
	{
		"AssocID" : 1023,
		"AssocCode" : "1568",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 1024,
		"AssocCode" : "847",
		"OwnerCount" : 642
	},
	{
		"AssocID" : 1025,
		"AssocCode" : "411",
		"OwnerCount" : 104
	},
	{
		"AssocID" : 1026,
		"AssocCode" : "1589",
		"OwnerCount" : 109
	},
	{
		"AssocID" : 1027,
		"AssocCode" : "1990",
		"OwnerCount" : 184
	},
	{
		"AssocID" : 1028,
		"AssocCode" : "2014",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 1029,
		"AssocCode" : "1815",
		"OwnerCount" : 130
	},
	{
		"AssocID" : 1030,
		"AssocCode" : "1837",
		"OwnerCount" : 170
	},
	{
		"AssocID" : 1031,
		"AssocCode" : "1846",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 1032,
		"AssocCode" : "1946",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 1033,
		"AssocCode" : "1952",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 1034,
		"AssocCode" : "1992",
		"OwnerCount" : 53
	},
	{
		"AssocID" : 1035,
		"AssocCode" : "2270",
		"OwnerCount" : 85
	},
	{
		"AssocID" : 1036,
		"AssocCode" : "2271",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 1037,
		"AssocCode" : "2281",
		"OwnerCount" : 441
	},
	{
		"AssocID" : 1038,
		"AssocCode" : "2291",
		"OwnerCount" : 212
	},
	{
		"AssocID" : 1039,
		"AssocCode" : "2252",
		"OwnerCount" : 177
	},
	{
		"AssocID" : 1040,
		"AssocCode" : "2253",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 1041,
		"AssocCode" : "2292",
		"OwnerCount" : 21
	},
	{
		"AssocID" : 1042,
		"AssocCode" : "2312",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 1043,
		"AssocCode" : "2265",
		"OwnerCount" : 108
	},
	{
		"AssocID" : 1044,
		"AssocCode" : "2308",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 1045,
		"AssocCode" : "2117",
		"OwnerCount" : 87
	},
	{
		"AssocID" : 1046,
		"AssocCode" : "2153",
		"OwnerCount" : 132
	},
	{
		"AssocID" : 1047,
		"AssocCode" : "1166",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 1048,
		"AssocCode" : "1175",
		"OwnerCount" : 1111
	},
	{
		"AssocID" : 1049,
		"AssocCode" : "1814",
		"OwnerCount" : 1089
	},
	{
		"AssocID" : 1050,
		"AssocCode" : "1783",
		"OwnerCount" : 967
	},
	{
		"AssocID" : 1051,
		"AssocCode" : "1440",
		"OwnerCount" : 53
	},
	{
		"AssocID" : 1052,
		"AssocCode" : "1477",
		"OwnerCount" : 90
	},
	{
		"AssocID" : 1053,
		"AssocCode" : "713",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 1054,
		"AssocCode" : "767",
		"OwnerCount" : 67
	},
	{
		"AssocID" : 1055,
		"AssocCode" : "1890",
		"OwnerCount" : 119
	},
	{
		"AssocID" : 1056,
		"AssocCode" : "1802",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 1058,
		"AssocCode" : "1831",
		"OwnerCount" : 578
	},
	{
		"AssocID" : 1059,
		"AssocCode" : "1243",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 1060,
		"AssocCode" : "639",
		"OwnerCount" : 435
	},
	{
		"AssocID" : 1061,
		"AssocCode" : "2209",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 1062,
		"AssocCode" : "1091",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 1063,
		"AssocCode" : "1604",
		"OwnerCount" : 236
	},
	{
		"AssocID" : 1064,
		"AssocCode" : "1045",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 1065,
		"AssocCode" : "1020",
		"OwnerCount" : 615
	},
	{
		"AssocID" : 1066,
		"AssocCode" : "1841",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 1067,
		"AssocCode" : "1851",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 1068,
		"AssocCode" : "1862",
		"OwnerCount" : 164
	},
	{
		"AssocID" : 1069,
		"AssocCode" : "1034",
		"OwnerCount" : 295
	},
	{
		"AssocID" : 1070,
		"AssocCode" : "590",
		"OwnerCount" : 14
	},
	{
		"AssocID" : 1071,
		"AssocCode" : "1369",
		"OwnerCount" : 207
	},
	{
		"AssocID" : 1072,
		"AssocCode" : "1995",
		"OwnerCount" : 54
	},
	{
		"AssocID" : 1073,
		"AssocCode" : "1693",
		"OwnerCount" : 87
	},
	{
		"AssocID" : 1074,
		"AssocCode" : "1709",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 1075,
		"AssocCode" : "1710",
		"OwnerCount" : 28
	},
	{
		"AssocID" : 1076,
		"AssocCode" : "1712",
		"OwnerCount" : 99
	},
	{
		"AssocID" : 1077,
		"AssocCode" : "1713",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 1078,
		"AssocCode" : "1787",
		"OwnerCount" : 591
	},
	{
		"AssocID" : 1079,
		"AssocCode" : "1823",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 1080,
		"AssocCode" : "1972",
		"OwnerCount" : 197
	},
	{
		"AssocID" : 1081,
		"AssocCode" : "1288",
		"OwnerCount" : 966
	},
	{
		"AssocID" : 1082,
		"AssocCode" : "1289",
		"OwnerCount" : 225
	},
	{
		"AssocID" : 1083,
		"AssocCode" : "1290",
		"OwnerCount" : 227
	},
	{
		"AssocID" : 1084,
		"AssocCode" : "1291",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 1085,
		"AssocCode" : "1292",
		"OwnerCount" : 188
	},
	{
		"AssocID" : 1086,
		"AssocCode" : "1293",
		"OwnerCount" : 233
	},
	{
		"AssocID" : 1087,
		"AssocCode" : "519",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 1088,
		"AssocCode" : "532",
		"OwnerCount" : 15
	},
	{
		"AssocID" : 1089,
		"AssocCode" : "514",
		"OwnerCount" : 224
	},
	{
		"AssocID" : 1090,
		"AssocCode" : "475",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 1091,
		"AssocCode" : "1353",
		"OwnerCount" : 166
	},
	{
		"AssocID" : 1092,
		"AssocCode" : "358",
		"OwnerCount" : 144
	},
	{
		"AssocID" : 1093,
		"AssocCode" : "1817",
		"OwnerCount" : 340
	},
	{
		"AssocID" : 1094,
		"AssocCode" : "867",
		"OwnerCount" : 230
	},
	{
		"AssocID" : 1095,
		"AssocCode" : "1718",
		"OwnerCount" : 21
	},
	{
		"AssocID" : 1096,
		"AssocCode" : "1916",
		"OwnerCount" : 140
	},
	{
		"AssocID" : 1097,
		"AssocCode" : "1921",
		"OwnerCount" : 44
	},
	{
		"AssocID" : 1098,
		"AssocCode" : "2023",
		"OwnerCount" : 36
	},
	{
		"AssocID" : 1099,
		"AssocCode" : "2221",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 1100,
		"AssocCode" : "1609",
		"OwnerCount" : 181
	},
	{
		"AssocID" : 1101,
		"AssocCode" : "1847",
		"OwnerCount" : 839
	},
	{
		"AssocID" : 1102,
		"AssocCode" : "1612",
		"OwnerCount" : 179
	},
	{
		"AssocID" : 1103,
		"AssocCode" : "374",
		"OwnerCount" : 7
	},
	{
		"AssocID" : 1104,
		"AssocCode" : "1753",
		"OwnerCount" : 74
	},
	{
		"AssocID" : 1105,
		"AssocCode" : "1641",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 1106,
		"AssocCode" : "2059",
		"OwnerCount" : 381
	},
	{
		"AssocID" : 1107,
		"AssocCode" : "687",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 1108,
		"AssocCode" : "1677",
		"OwnerCount" : 228
	},
	{
		"AssocID" : 1109,
		"AssocCode" : "405",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 1110,
		"AssocCode" : "1238",
		"OwnerCount" : 102
	},
	{
		"AssocID" : 1111,
		"AssocCode" : "1308",
		"OwnerCount" : 97
	},
	{
		"AssocID" : 1112,
		"AssocCode" : "1266",
		"OwnerCount" : 98
	},
	{
		"AssocID" : 1113,
		"AssocCode" : "1309",
		"OwnerCount" : 114
	},
	{
		"AssocID" : 1114,
		"AssocCode" : "2222",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 1115,
		"AssocCode" : "2315",
		"OwnerCount" : 193
	},
	{
		"AssocID" : 1116,
		"AssocCode" : "2214",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 1117,
		"AssocCode" : "2336",
		"OwnerCount" : 76
	},
	{
		"AssocID" : 1118,
		"AssocCode" : "2324",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 1119,
		"AssocCode" : "2314",
		"OwnerCount" : 92
	},
	{
		"AssocID" : 1120,
		"AssocCode" : "2317",
		"OwnerCount" : 94
	},
	{
		"AssocID" : 1121,
		"AssocCode" : "2320",
		"OwnerCount" : 165
	},
	{
		"AssocID" : 1122,
		"AssocCode" : "2321",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 1123,
		"AssocCode" : "2323",
		"OwnerCount" : 236
	},
	{
		"AssocID" : 1124,
		"AssocCode" : "2328",
		"OwnerCount" : 38
	},
	{
		"AssocID" : 1126,
		"AssocCode" : "2313",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 1128,
		"AssocCode" : "2333",
		"OwnerCount" : 128
	},
	{
		"AssocID" : 1129,
		"AssocCode" : "2337",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 1130,
		"AssocCode" : "2338",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 1132,
		"AssocCode" : "2339",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 1133,
		"AssocCode" : "2322",
		"OwnerCount" : 344
	},
	{
		"AssocID" : 1134,
		"AssocCode" : "2346",
		"OwnerCount" : 61
	},
	{
		"AssocID" : 1135,
		"AssocCode" : "2340",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 1136,
		"AssocCode" : "2329",
		"OwnerCount" : 76
	},
	{
		"AssocID" : 1137,
		"AssocCode" : "2342",
		"OwnerCount" : 49
	},
	{
		"AssocID" : 1138,
		"AssocCode" : "2344",
		"OwnerCount" : 143
	},
	{
		"AssocID" : 1139,
		"AssocCode" : "2331",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 1140,
		"AssocCode" : "2332",
		"OwnerCount" : 61
	},
	{
		"AssocID" : 1141,
		"AssocCode" : "2341",
		"OwnerCount" : 155
	},
	{
		"AssocID" : 1142,
		"AssocCode" : "2325",
		"OwnerCount" : 582
	},
	{
		"AssocID" : 1143,
		"AssocCode" : "2334",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 1144,
		"AssocCode" : "2350",
		"OwnerCount" : 9
	},
	{
		"AssocID" : 1145,
		"AssocCode" : "2348",
		"OwnerCount" : 81
	},
	{
		"AssocID" : 1146,
		"AssocCode" : "2351",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 1147,
		"AssocCode" : "2345",
		"OwnerCount" : 64
	},
	{
		"AssocID" : 1148,
		"AssocCode" : "2326",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 1149,
		"AssocCode" : "2327",
		"OwnerCount" : 156
	},
	{
		"AssocID" : 1150,
		"AssocCode" : "2349",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 1151,
		"AssocCode" : "2335",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 1152,
		"AssocCode" : "2355",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 1153,
		"AssocCode" : "2358",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 1154,
		"AssocCode" : "2356",
		"OwnerCount" : 91
	},
	{
		"AssocID" : 1155,
		"AssocCode" : "2357",
		"OwnerCount" : 37
	},
	{
		"AssocID" : 1156,
		"AssocCode" : "2343",
		"OwnerCount" : 165
	},
	{
		"AssocID" : 1163,
		"AssocCode" : "2353",
		"OwnerCount" : 120
	},
	{
		"AssocID" : 1164,
		"AssocCode" : "2352",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 1165,
		"AssocCode" : "2361",
		"OwnerCount" : 193
	},
	{
		"AssocID" : 1166,
		"AssocCode" : "2363",
		"OwnerCount" : 71
	},
	{
		"AssocID" : 1168,
		"AssocCode" : "2365",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 1169,
		"AssocCode" : "2362",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 1170,
		"AssocCode" : "2366",
		"OwnerCount" : 97
	},
	{
		"AssocID" : 1171,
		"AssocCode" : "2359",
		"OwnerCount" : 28
	},
	{
		"AssocID" : 1172,
		"AssocCode" : "2347",
		"OwnerCount" : 184
	},
	{
		"AssocID" : 1173,
		"AssocCode" : "2364",
		"OwnerCount" : 74
	},
	{
		"AssocID" : 1174,
		"AssocCode" : "2409",
		"OwnerCount" : 260
	},
	{
		"AssocID" : 1175,
		"AssocCode" : "2410",
		"OwnerCount" : 73
	},
	{
		"AssocID" : 1176,
		"AssocCode" : "2411",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 1177,
		"AssocCode" : "2412",
		"OwnerCount" : 51
	},
	{
		"AssocID" : 1178,
		"AssocCode" : "2413",
		"OwnerCount" : 120
	},
	{
		"AssocID" : 1179,
		"AssocCode" : "2377",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 1180,
		"AssocCode" : "2414",
		"OwnerCount" : 6
	},
	{
		"AssocID" : 1181,
		"AssocCode" : "2378",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 1182,
		"AssocCode" : "2379",
		"OwnerCount" : 36
	},
	{
		"AssocID" : 1183,
		"AssocCode" : "2416",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 1184,
		"AssocCode" : "2380",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 1185,
		"AssocCode" : "2417",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 1186,
		"AssocCode" : "2418",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 1187,
		"AssocCode" : "2381",
		"OwnerCount" : 159
	},
	{
		"AssocID" : 1188,
		"AssocCode" : "2419",
		"OwnerCount" : 87
	},
	{
		"AssocID" : 1189,
		"AssocCode" : "2382",
		"OwnerCount" : 46
	},
	{
		"AssocID" : 1190,
		"AssocCode" : "2383",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 1191,
		"AssocCode" : "2384",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 1193,
		"AssocCode" : "2385",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 1194,
		"AssocCode" : "2386",
		"OwnerCount" : 49
	},
	{
		"AssocID" : 1195,
		"AssocCode" : "2387",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 1196,
		"AssocCode" : "2388",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 1197,
		"AssocCode" : "2421",
		"OwnerCount" : 4
	},
	{
		"AssocID" : 1198,
		"AssocCode" : "2422",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 1199,
		"AssocCode" : "2423",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 1200,
		"AssocCode" : "2389",
		"OwnerCount" : 23
	},
	{
		"AssocID" : 1203,
		"AssocCode" : "2390",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 1204,
		"AssocCode" : "2391",
		"OwnerCount" : 136
	},
	{
		"AssocID" : 1205,
		"AssocCode" : "2392",
		"OwnerCount" : 38
	},
	{
		"AssocID" : 1206,
		"AssocCode" : "2393",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 1207,
		"AssocCode" : "2394",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 1208,
		"AssocCode" : "2395",
		"OwnerCount" : 217
	},
	{
		"AssocID" : 1209,
		"AssocCode" : "2396",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 1211,
		"AssocCode" : "2398",
		"OwnerCount" : 70
	},
	{
		"AssocID" : 1212,
		"AssocCode" : "2399",
		"OwnerCount" : 36
	},
	{
		"AssocID" : 1213,
		"AssocCode" : "2400",
		"OwnerCount" : 10
	},
	{
		"AssocID" : 1214,
		"AssocCode" : "2401",
		"OwnerCount" : 52
	},
	{
		"AssocID" : 1215,
		"AssocCode" : "2402",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 1216,
		"AssocCode" : "2403",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 1217,
		"AssocCode" : "2404",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 1218,
		"AssocCode" : "2426",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 1220,
		"AssocCode" : "2428",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 1221,
		"AssocCode" : "2405",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 1222,
		"AssocCode" : "2406",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 1223,
		"AssocCode" : "2407",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 1224,
		"AssocCode" : "2408",
		"OwnerCount" : 188
	},
	{
		"AssocID" : 1225,
		"AssocCode" : "2429",
		"OwnerCount" : 128
	},
	{
		"AssocID" : 1226,
		"AssocCode" : "2430",
		"OwnerCount" : 23
	},
	{
		"AssocID" : 1227,
		"AssocCode" : "2431",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 1228,
		"AssocCode" : "2432",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 1229,
		"AssocCode" : "2438",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 1230,
		"AssocCode" : "2433",
		"OwnerCount" : 121
	},
	{
		"AssocID" : 1231,
		"AssocCode" : "2434",
		"OwnerCount" : 31
	},
	{
		"AssocID" : 1232,
		"AssocCode" : "2435",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 1233,
		"AssocCode" : "2437",
		"OwnerCount" : 150
	},
	{
		"AssocID" : 1234,
		"AssocCode" : "2436",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 1235,
		"AssocCode" : "2425",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 1236,
		"AssocCode" : "2415",
		"OwnerCount" : 122
	},
	{
		"AssocID" : 1238,
		"AssocCode" : "2360",
		"OwnerCount" : 152
	},
	{
		"AssocID" : 1239,
		"AssocCode" : "2367",
		"OwnerCount" : 98
	},
	{
		"AssocID" : 1240,
		"AssocCode" : "2369",
		"OwnerCount" : 348
	},
	{
		"AssocID" : 1241,
		"AssocCode" : "2442",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 1242,
		"AssocCode" : "2372",
		"OwnerCount" : 69
	},
	{
		"AssocID" : 1243,
		"AssocCode" : "2368",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 1244,
		"AssocCode" : "2439",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 1245,
		"AssocCode" : "2373",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 1246,
		"AssocCode" : "2375",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 1247,
		"AssocCode" : "2444",
		"OwnerCount" : 11
	},
	{
		"AssocID" : 1248,
		"AssocCode" : "2370",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 1249,
		"AssocCode" : "2443",
		"OwnerCount" : 79
	},
	{
		"AssocID" : 1250,
		"AssocCode" : "2442",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 1251,
		"AssocCode" : "2440",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 1253,
		"AssocCode" : "2129",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 1254,
		"AssocCode" : "2374",
		"OwnerCount" : 16
	},
	{
		"AssocID" : 1255,
		"AssocCode" : "2371",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 1256,
		"AssocCode" : "2446",
		"OwnerCount" : 260
	},
	{
		"AssocID" : 1257,
		"AssocCode" : "2445",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 1258,
		"AssocCode" : "2447",
		"OwnerCount" : 120
	},
	{
		"AssocID" : 1259,
		"AssocCode" : "2451",
		"OwnerCount" : 207
	},
	{
		"AssocID" : 1261,
		"AssocCode" : "2448",
		"OwnerCount" : 52
	},
	{
		"AssocID" : 1262,
		"AssocCode" : "2452",
		"OwnerCount" : 136
	},
	{
		"AssocID" : 1263,
		"AssocCode" : "2131",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 1264,
		"AssocCode" : "2130",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 1265,
		"AssocCode" : "2450",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 1266,
		"AssocCode" : "2453",
		"OwnerCount" : 574
	},
	{
		"AssocID" : 1267,
		"AssocCode" : "2454",
		"OwnerCount" : 41
	},
	{
		"AssocID" : 1268,
		"AssocCode" : "2456",
		"OwnerCount" : 476
	},
	{
		"AssocID" : 1269,
		"AssocCode" : "2457",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 1270,
		"AssocCode" : "2458",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 1271,
		"AssocCode" : "2459",
		"OwnerCount" : 59
	},
	{
		"AssocID" : 1272,
		"AssocCode" : "2460",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 1273,
		"AssocCode" : "2467",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 1274,
		"AssocCode" : "2462",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 1275,
		"AssocCode" : "2455",
		"OwnerCount" : 101
	},
	{
		"AssocID" : 1276,
		"AssocCode" : "2469",
		"OwnerCount" : 39
	},
	{
		"AssocID" : 1277,
		"AssocCode" : "2463",
		"OwnerCount" : 30
	},
	{
		"AssocID" : 1279,
		"AssocCode" : "2461",
		"OwnerCount" : 29
	},
	{
		"AssocID" : 1280,
		"AssocCode" : "2464",
		"OwnerCount" : 4
	},
	{
		"AssocID" : 1281,
		"AssocCode" : "2470",
		"OwnerCount" : 7
	},
	{
		"AssocID" : 1282,
		"AssocCode" : "2468",
		"OwnerCount" : 734
	},
	{
		"AssocID" : 1283,
		"AssocCode" : "2471",
		"OwnerCount" : 123
	},
	{
		"AssocID" : 1284,
		"AssocCode" : "2466",
		"OwnerCount" : 10
	},
	{
		"AssocID" : 1285,
		"AssocCode" : "2473",
		"OwnerCount" : 79
	},
	{
		"AssocID" : 1286,
		"AssocCode" : "2472",
		"OwnerCount" : 51
	},
	{
		"AssocID" : 1287,
		"AssocCode" : "2477",
		"OwnerCount" : 17
	},
	{
		"AssocID" : 1288,
		"AssocCode" : "2476",
		"OwnerCount" : 148
	},
	{
		"AssocID" : 1289,
		"AssocCode" : "2465",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 1290,
		"AssocCode" : "2475",
		"OwnerCount" : 113
	},
	{
		"AssocID" : 1291,
		"AssocCode" : "2474",
		"OwnerCount" : 96
	},
	{
		"AssocID" : 1292,
		"AssocCode" : "2479",
		"OwnerCount" : 14
	},
	{
		"AssocID" : 1293,
		"AssocCode" : "2481",
		"OwnerCount" : 169
	},
	{
		"AssocID" : 1295,
		"AssocCode" : "2482",
		"OwnerCount" : 229
	},
	{
		"AssocID" : 1296,
		"AssocCode" : "2483",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 1297,
		"AssocCode" : "2478",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 1298,
		"AssocCode" : "2484",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 1299,
		"AssocCode" : "2490",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 1300,
		"AssocCode" : "2489",
		"OwnerCount" : 67
	},
	{
		"AssocID" : 1301,
		"AssocCode" : "2491",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 1302,
		"AssocCode" : "2486",
		"OwnerCount" : 119
	},
	{
		"AssocID" : 1303,
		"AssocCode" : "2492",
		"OwnerCount" : 7
	},
	{
		"AssocID" : 1304,
		"AssocCode" : "2493",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 1305,
		"AssocCode" : "2487",
		"OwnerCount" : 1133
	},
	{
		"AssocID" : 1306,
		"AssocCode" : "2494",
		"OwnerCount" : 2
	},
	{
		"AssocID" : 1307,
		"AssocCode" : "2495",
		"OwnerCount" : 2
	},
	{
		"AssocID" : 1308,
		"AssocCode" : "2485",
		"OwnerCount" : 66
	},
	{
		"AssocID" : 1309,
		"AssocCode" : "2496",
		"OwnerCount" : 100
	},
	{
		"AssocID" : 1310,
		"AssocCode" : "2488",
		"OwnerCount" : 94
	},
	{
		"AssocID" : 1311,
		"AssocCode" : "2497",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 1312,
		"AssocCode" : "2498",
		"OwnerCount" : 608
	},
	{
		"AssocID" : 1313,
		"AssocCode" : "2499",
		"OwnerCount" : 101
	},
	{
		"AssocID" : 1314,
		"AssocCode" : "2500",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 1315,
		"AssocCode" : "2501",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 1316,
		"AssocCode" : "2505",
		"OwnerCount" : 57
	},
	{
		"AssocID" : 1317,
		"AssocCode" : "2504",
		"OwnerCount" : 132
	},
	{
		"AssocID" : 1318,
		"AssocCode" : "2506",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 1319,
		"AssocCode" : "2503",
		"OwnerCount" : 38
	},
	{
		"AssocID" : 1320,
		"AssocCode" : "2508",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 1323,
		"AssocCode" : "2513",
		"OwnerCount" : 47
	},
	{
		"AssocID" : 1324,
		"AssocCode" : "2511",
		"OwnerCount" : 229
	},
	{
		"AssocID" : 1325,
		"AssocCode" : "2510",
		"OwnerCount" : 404
	},
	{
		"AssocID" : 1326,
		"AssocCode" : "2507",
		"OwnerCount" : 5
	},
	{
		"AssocID" : 1327,
		"AssocCode" : "2514",
		"OwnerCount" : 108
	},
	{
		"AssocID" : 1328,
		"AssocCode" : "2502",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 1329,
		"AssocCode" : "2512",
		"OwnerCount" : 147
	},
	{
		"AssocID" : 1330,
		"AssocCode" : "2518",
		"OwnerCount" : 65
	},
	{
		"AssocID" : 1331,
		"AssocCode" : "2515",
		"OwnerCount" : 3
	},
	{
		"AssocID" : 1332,
		"AssocCode" : "2517",
		"OwnerCount" : 131
	},
	{
		"AssocID" : 1333,
		"AssocCode" : "2520",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 1334,
		"AssocCode" : "2519",
		"OwnerCount" : 62
	},
	{
		"AssocID" : 1335,
		"AssocCode" : "2522",
		"OwnerCount" : 188
	},
	{
		"AssocID" : 1336,
		"AssocCode" : "2509",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 1337,
		"AssocCode" : "2523",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 1338,
		"AssocCode" : "2525",
		"OwnerCount" : 32
	},
	{
		"AssocID" : 1339,
		"AssocCode" : "2516",
		"OwnerCount" : 158
	},
	{
		"AssocID" : 1340,
		"AssocCode" : "2530",
		"OwnerCount" : 61
	},
	{
		"AssocID" : 1341,
		"AssocCode" : "2527",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 1342,
		"AssocCode" : "2529",
		"OwnerCount" : 303
	},
	{
		"AssocID" : 1343,
		"AssocCode" : "2528",
		"OwnerCount" : 252
	},
	{
		"AssocID" : 1344,
		"AssocCode" : "2524",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 1345,
		"AssocCode" : "2532",
		"OwnerCount" : 35
	},
	{
		"AssocID" : 1346,
		"AssocCode" : "2531",
		"OwnerCount" : 106
	},
	{
		"AssocID" : 1347,
		"AssocCode" : "2526",
		"OwnerCount" : 165
	},
	{
		"AssocID" : 1348,
		"AssocCode" : "2521",
		"OwnerCount" : 188
	},
	{
		"AssocID" : 1349,
		"AssocCode" : "2537",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 1350,
		"AssocCode" : "2533",
		"OwnerCount" : 178
	},
	{
		"AssocID" : 1351,
		"AssocCode" : "2538",
		"OwnerCount" : 192
	},
	{
		"AssocID" : 1352,
		"AssocCode" : "2534",
		"OwnerCount" : 68
	},
	{
		"AssocID" : 1353,
		"AssocCode" : "2543",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 1354,
		"AssocCode" : "2542",
		"OwnerCount" : 368
	},
	{
		"AssocID" : 1355,
		"AssocCode" : "2535",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 1356,
		"AssocCode" : "2545",
		"OwnerCount" : 91
	},
	{
		"AssocID" : 1357,
		"AssocCode" : "2553",
		"OwnerCount" : 84
	},
	{
		"AssocID" : 1358,
		"AssocCode" : "2551",
		"OwnerCount" : 74
	},
	{
		"AssocID" : 1359,
		"AssocCode" : "2555",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 1360,
		"AssocCode" : "2554",
		"OwnerCount" : 281
	},
	{
		"AssocID" : 1361,
		"AssocCode" : "2552",
		"OwnerCount" : 140
	},
	{
		"AssocID" : 1362,
		"AssocCode" : "2549",
		"OwnerCount" : 93
	},
	{
		"AssocID" : 1363,
		"AssocCode" : "2550",
		"OwnerCount" : 101
	},
	{
		"AssocID" : 1364,
		"AssocCode" : "2561",
		"OwnerCount" : 228
	},
	{
		"AssocID" : 1365,
		"AssocCode" : "2541",
		"OwnerCount" : 940
	},
	{
		"AssocID" : 1366,
		"AssocCode" : "2564",
		"OwnerCount" : 102
	},
	{
		"AssocID" : 1367,
		"AssocCode" : "2560",
		"OwnerCount" : 283
	},
	{
		"AssocID" : 1368,
		"AssocCode" : "2565",
		"OwnerCount" : 110
	},
	{
		"AssocID" : 1369,
		"AssocCode" : "2562",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 1370,
		"AssocCode" : "2563",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 1371,
		"AssocCode" : "2546",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 1372,
		"AssocCode" : "2548",
		"OwnerCount" : 58
	},
	{
		"AssocID" : 1373,
		"AssocCode" : "2567",
		"OwnerCount" : 77
	},
	{
		"AssocID" : 1374,
		"AssocCode" : "2568",
		"OwnerCount" : 20
	},
	{
		"AssocID" : 1375,
		"AssocCode" : "2557",
		"OwnerCount" : 13
	},
	{
		"AssocID" : 1376,
		"AssocCode" : "2570",
		"OwnerCount" : 96
	},
	{
		"AssocID" : 1377,
		"AssocCode" : "2575",
		"OwnerCount" : 257
	},
	{
		"AssocID" : 1378,
		"AssocCode" : "2540",
		"OwnerCount" : 1287
	},
	{
		"AssocID" : 1379,
		"AssocCode" : "2569",
		"OwnerCount" : 186
	},
	{
		"AssocID" : 1380,
		"AssocCode" : "2573",
		"OwnerCount" : 156
	},
	{
		"AssocID" : 1381,
		"AssocCode" : "2536",
		"OwnerCount" : 176
	},
	{
		"AssocID" : 1382,
		"AssocCode" : "2574",
		"OwnerCount" : 400
	},
	{
		"AssocID" : 1383,
		"AssocCode" : "2571",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 1384,
		"AssocCode" : "2572",
		"OwnerCount" : 31
	},
	{
		"AssocID" : 1385,
		"AssocCode" : "2576",
		"OwnerCount" : 116
	},
	{
		"AssocID" : 1386,
		"AssocCode" : "2580",
		"OwnerCount" : 75
	},
	{
		"AssocID" : 1387,
		"AssocCode" : "2581",
		"OwnerCount" : 52
	},
	{
		"AssocID" : 1388,
		"AssocCode" : "2583",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 1389,
		"AssocCode" : "2577",
		"OwnerCount" : 23
	},
	{
		"AssocID" : 1390,
		"AssocCode" : "2579",
		"OwnerCount" : 81
	},
	{
		"AssocID" : 1391,
		"AssocCode" : "2539",
		"OwnerCount" : 18
	},
	{
		"AssocID" : 1392,
		"AssocCode" : "2566",
		"OwnerCount" : 81
	},
	{
		"AssocID" : 1393,
		"AssocCode" : "2588",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 1394,
		"AssocCode" : "2582",
		"OwnerCount" : 128
	},
	{
		"AssocID" : 1395,
		"AssocCode" : "2589",
		"OwnerCount" : 293
	},
	{
		"AssocID" : 1396,
		"AssocCode" : "2587",
		"OwnerCount" : 174
	},
	{
		"AssocID" : 1397,
		"AssocCode" : "2584",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 1398,
		"AssocCode" : "2590",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 1399,
		"AssocCode" : "2591",
		"OwnerCount" : 105
	},
	{
		"AssocID" : 1400,
		"AssocCode" : "2598",
		"OwnerCount" : 127
	},
	{
		"AssocID" : 1401,
		"AssocCode" : "2593",
		"OwnerCount" : 82
	},
	{
		"AssocID" : 1402,
		"AssocCode" : "2592",
		"OwnerCount" : 76
	},
	{
		"AssocID" : 1403,
		"AssocCode" : "2586",
		"OwnerCount" : 19
	},
	{
		"AssocID" : 1404,
		"AssocCode" : "2585",
		"OwnerCount" : 42
	},
	{
		"AssocID" : 1405,
		"AssocCode" : "2599",
		"OwnerCount" : 94
	},
	{
		"AssocID" : 1406,
		"AssocCode" : "2597",
		"OwnerCount" : 8
	},
	{
		"AssocID" : 1407,
		"AssocCode" : "2603",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 1408,
		"AssocCode" : "2602",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 1409,
		"AssocCode" : "2601",
		"OwnerCount" : 6
	},
	{
		"AssocID" : 1410,
		"AssocCode" : "2594",
		"OwnerCount" : 160
	},
	{
		"AssocID" : 1411,
		"AssocCode" : "2605",
		"OwnerCount" : 77
	},
	{
		"AssocID" : 1412,
		"AssocCode" : "2595",
		"OwnerCount" : 79
	},
	{
		"AssocID" : 1413,
		"AssocCode" : "2578",
		"OwnerCount" : 73
	},
	{
		"AssocID" : 1414,
		"AssocCode" : "2604",
		"OwnerCount" : 137
	},
	{
		"AssocID" : 1415,
		"AssocCode" : "2544",
		"OwnerCount" : 31
	},
	{
		"AssocID" : 1416,
		"AssocCode" : "2606",
		"OwnerCount" : 207
	},
	{
		"AssocID" : 1417,
		"AssocCode" : "2607",
		"OwnerCount" : 23
	},
	{
		"AssocID" : 1418,
		"AssocCode" : "2610",
		"OwnerCount" : 243
	},
	{
		"AssocID" : 1419,
		"AssocCode" : "2613",
		"OwnerCount" : 85
	},
	{
		"AssocID" : 1420,
		"AssocCode" : "2600",
		"OwnerCount" : 12
	},
	{
		"AssocID" : 1421,
		"AssocCode" : "2611",
		"OwnerCount" : 265
	},
	{
		"AssocID" : 1422,
		"AssocCode" : "2608",
		"OwnerCount" : 101
	},
	{
		"AssocID" : 1423,
		"AssocCode" : "2614",
		"OwnerCount" : 145
	},
	{
		"AssocID" : 1424,
		"AssocCode" : "2615",
		"OwnerCount" : 158
	},
	{
		"AssocID" : 1425,
		"AssocCode" : "2559",
		"OwnerCount" : 27
	},
	{
		"AssocID" : 1426,
		"AssocCode" : "2618",
		"OwnerCount" : 22
	},
	{
		"AssocID" : 1427,
		"AssocCode" : "2612",
		"OwnerCount" : 40
	},
	{
		"AssocID" : 1428,
		"AssocCode" : "2609",
		"OwnerCount" : 55
	},
	{
		"AssocID" : 1429,
		"AssocCode" : "2617",
		"OwnerCount" : 212
	},
	{
		"AssocID" : 1430,
		"AssocCode" : "2596",
		"OwnerCount" : 80
	},
	{
		"AssocID" : 1431,
		"AssocCode" : "2616",
		"OwnerCount" : 45
	},
	{
		"AssocID" : 1433,
		"AssocCode" : "2620",
		"OwnerCount" : 44
	},
	{
		"AssocID" : 1434,
		"AssocCode" : "2619",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 1435,
		"AssocCode" : "2622",
		"OwnerCount" : 199
	},
	{
		"AssocID" : 1436,
		"AssocCode" : "2621",
		"OwnerCount" : 56
	},
	{
		"AssocID" : 1437,
		"AssocCode" : "2547",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 1438,
		"AssocCode" : "2624",
		"OwnerCount" : 194
	},
	{
		"AssocID" : 1439,
		"AssocCode" : "2623",
		"OwnerCount" : 63
	},
	{
		"AssocID" : 1440,
		"AssocCode" : "2625",
		"OwnerCount" : 24
	},
	{
		"AssocID" : 1441,
		"AssocCode" : "2629",
		"OwnerCount" : 109
	},
	{
		"AssocID" : 1442,
		"AssocCode" : "2628",
		"OwnerCount" : 149
	},
	{
		"AssocID" : 1443,
		"AssocCode" : "2633",
		"OwnerCount" : 92
	},
	{
		"AssocID" : 1444,
		"AssocCode" : "2632",
		"OwnerCount" : 128
	},
	{
		"AssocID" : 1445,
		"AssocCode" : "2630",
		"OwnerCount" : 257
	},
	{
		"AssocID" : 1446,
		"AssocCode" : "2631",
		"OwnerCount" : 72
	},
	{
		"AssocID" : 1447,
		"AssocCode" : "2558",
		"OwnerCount" : 53
	},
	{
		"AssocID" : 1448,
		"AssocCode" : "2634",
		"OwnerCount" : 23
	},
	{
		"AssocID" : 1449,
		"AssocCode" : "2636",
		"OwnerCount" : 33
	},
	{
		"AssocID" : 1450,
		"AssocCode" : "2640",
		"OwnerCount" : 62
	},
	{
		"AssocID" : 1451,
		"AssocCode" : "2642",
		"OwnerCount" : 50
	},
	{
		"AssocID" : 1452,
		"AssocCode" : "2626",
		"OwnerCount" : 1468
	},
	{
		"AssocID" : 1453,
		"AssocCode" : "2639",
		"OwnerCount" : 91
	},
	{
		"AssocID" : 1454,
		"AssocCode" : "2635",
		"OwnerCount" : 184
	},
	{
		"AssocID" : 1455,
		"AssocCode" : "2638",
		"OwnerCount" : 193
	},
	{
		"AssocID" : 1456,
		"AssocCode" : "2641",
		"OwnerCount" : 183
	},
	{
		"AssocID" : 1457,
		"AssocCode" : "2637",
		"OwnerCount" : 151
	},
	{
		"AssocID" : 1458,
		"AssocCode" : "2645",
		"OwnerCount" : 315
	},
	{
		"AssocID" : 1459,
		"AssocCode" : "2644",
		"OwnerCount" : 34
	},
	{
		"AssocID" : 1460,
		"AssocCode" : "2647",
		"OwnerCount" : 60
	},
	{
		"AssocID" : 1461,
		"AssocCode" : "2646",
		"OwnerCount" : 98
	},
	{
		"AssocID" : 1462,
		"AssocCode" : "2649",
		"OwnerCount" : 479
	},
	{
		"AssocID" : 1463,
		"AssocCode" : "2652",
		"OwnerCount" : 26
	},
	{
		"AssocID" : 1464,
		"AssocCode" : "2650",
		"OwnerCount" : 149
	},
	{
		"AssocID" : 1465,
		"AssocCode" : "2654",
		"OwnerCount" : 74
	},
	{
		"AssocID" : 1466,
		"AssocCode" : "2651",
		"OwnerCount" : 48
	},
	{
		"AssocID" : 1467,
		"AssocCode" : "2643",
		"OwnerCount" : 151
	},
	{
		"AssocID" : 1468,
		"AssocCode" : "2648",
		"OwnerCount" : 25
	},
	{
		"AssocID" : 1469,
		"AssocCode" : "2656",
		"OwnerCount" : 56
	}
    ]
    

    count = 0
    l = []
    for record in data :
        if record['AssocCode'].isdigit() :
            property_obj = Property.objects.filter(property_code=record['AssocCode']).first()
            if property_obj :
                count += 1
                property_obj.property_count = record['OwnerCount']
                property_obj.save()
            else :
                l.append(record['AssocCode'])    

    print(count)
    print(l)
