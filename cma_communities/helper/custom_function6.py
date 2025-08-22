from property_management.models import *
from accounts.models import *


def lost_data2023() :
    records = [
    {"Association Name": "Sweetgrass Estates Oa", "Monthly Fee": 500.00, "Month Lost": "JAN"},
    {"Association Name": "Highlands Park Owners Assn", "Monthly Fee": 807.84, "Month Lost": "JAN"},
    {"Association Name": "Gates at Bouldercrest UOA", "Monthly Fee": 1500.00, "Month Lost": "JAN"},
    {"Association Name": "Brighton Master Assn", "Monthly Fee": 100.00, "Month Lost": "JAN"},
    {"Association Name": "Caroleton Assn", "Monthly Fee": 343.25, "Month Lost": "JAN"},
    {"Association Name": "Caroleton Townhomes Assn", "Monthly Fee": 300.00, "Month Lost": "JAN"},
    {"Association Name": "Crawford Creek CA", "Monthly Fee": 3343.33, "Month Lost": "JAN"},
    {"Association Name": "Emerson At Crawford Creek", "Monthly Fee": 300.00, "Month Lost": "JAN"},
    {"Association Name": "Sinclair HOA", "Monthly Fee": 335.00, "Month Lost": "JAN"},
    {"Association Name": "Bishops Gate Townhome Assn", "Monthly Fee": 1106.25, "Month Lost": "JAN"},
    {"Association Name": "Preserve at Nesbit Ferry", "Monthly Fee": 937.12, "Month Lost": "JAN"},
    {"Association Name": "Magnolias NA", "Monthly Fee": 1017.00, "Month Lost": "JAN"},
    {"Association Name": "Woodlands at Saraland POA", "Monthly Fee": 220.00, "Month Lost": "JAN"},
    {"Association Name": "Steeplechase Condo", "Monthly Fee": 940.00, "Month Lost": "JAN"},
    {"Association Name": "Blueberry Hill HOA", "Monthly Fee": 150.00, "Month Lost": "JAN"},
    {"Association Name": "Woodlawn Phase 2 -  3 POA 1-31-23", "Monthly Fee": 250.00, "Month Lost": "JAN"},
    {"Association Name": "Bent Pines", "Monthly Fee": 1050.00, "Month Lost": "FEB"},
    {"Association Name": "Swift Creek COA", "Monthly Fee": 1096.00, "Month Lost": "FEB"},
    {"Association Name": "Firethorne Oa", "Monthly Fee": 1722.00, "Month Lost": "FEB"},
    {"Association Name": "Woodlands At Saraland Ph 3 Oa", "Monthly Fee": 250.00, "Month Lost": "FEB"},
    {"Association Name": "Osprey Ridge COA", "Monthly Fee": 350.00, "Month Lost": "FEB"},
    {"Association Name": "Magnolia Trace", "Monthly Fee": 1000.00, "Month Lost": "FEB"},
    {"Association Name": "Gaineswood POA", "Monthly Fee": 350.00, "Month Lost": "FEB"},
    {"Association Name": "Orchid Isles East Townhomes HOA", "Monthly Fee": 1008.00, "Month Lost": "FEB"},
    {"Association Name": "Glenleigh HOA", "Monthly Fee": 950.00, "Month Lost": "FEB"},
    {"Association Name": "Waterside Resort OA", "Monthly Fee": 650.00, "Month Lost": "FEB"},
    {"Association Name": "Links at Canebrake OA", "Monthly Fee": 1050.00, "Month Lost": "FEB"},
    {"Association Name": "Bridlewood Farms HOA", "Monthly Fee": 450.00, "Month Lost": "FEB"},
    {"Association Name": "Rosefield OA", "Monthly Fee": 575.00, "Month Lost": "FEB"},
    {"Association Name": "Annelise Park CA", "Monthly Fee": 486.00, "Month Lost": "MAR"},
    {"Association Name": "Ridgecreek Condo", "Monthly Fee": 495.00, "Month Lost": "MAR"},
    {"Association Name": "Heritage Square UOA", "Monthly Fee": 1060.00, "Month Lost": "MAR"},
    {"Association Name": "Fox Creek HOA", "Monthly Fee": 630.00, "Month Lost": "MAR"},
    {"Association Name": "Kennebec OA", "Monthly Fee": 866.00, "Month Lost": "MAR"},
    {"Association Name": "Greenwood Industrial Park OA", "Monthly Fee": 2160.00, "Month Lost": "MAR"},
    {"Association Name": "Rileywood POA", "Monthly Fee": 300.00, "Month Lost": "MAR"},
    {"Association Name": "Jessica Creek POA", "Monthly Fee": 495.00, "Month Lost": "MAR"},
    {"Association Name": "Kingwood Garden", "Monthly Fee": 1172.50, "Month Lost": "MAR"},
    {"Association Name": "Lenox Pointe OA", "Monthly Fee": 1075.00, "Month Lost": "MAR"},
    {"Association Name": "Savannah Village HOA", "Monthly Fee": 686.00, "Month Lost": "MAR"},
    {"Association Name": "Dunwoody Springs CA", "Monthly Fee": 1518.43, "Month Lost": "MAR"},
    {"Association Name": "Towns at the Junction CA", "Monthly Fee": 825.00, "Month Lost": "MAR"},
    {"Association Name": "Wintergreen Condo", "Monthly Fee": 2548.10, "Month Lost": "MAR"},
    {"Association Name": "Wetherbrooke NA", "Monthly Fee": 648.00, "Month Lost": "MAR"},
    {"Association Name": "North Lake HOA", "Monthly Fee": 450.00, "Month Lost": "MAR"},
    {"Association Name": "Gardens Condo", "Monthly Fee": 1839.67, "Month Lost": "MAR"},
    {"Association Name": "Marion Place HOA", "Monthly Fee": 900.00, "Month Lost": "MAR"},
    {"Association Name": "Montego Manor", "Monthly Fee": 522.50, "Month Lost": "MAR"},
    {"Association Name": "Blackstone Lakes Oa", "Monthly Fee": 1075.00, "Month Lost": "APR"},
    {"Association Name": "Carlyle Woods Condos", "Monthly Fee": 3840.00, "Month Lost": "APR"},
    {"Association Name": "Historic Malbis POA", "Monthly Fee": 1000.00, "Month Lost": "APR"},
    {"Association Name": "Gulf Winds East OA", "Monthly Fee": 1820.00, "Month Lost": "APR"},
    {"Association Name": "Heritage at Roswell NA", "Monthly Fee": 4177.95, "Month Lost": "APR"},
    {"Association Name": "Collier Place HOA", "Monthly Fee": 495.00, "Month Lost": "APR"},
    {"Association Name": "Autumn Lake HOA", "Monthly Fee": 1083.00, "Month Lost": "APR"},
    {"Association Name": "Greer Park HOA", "Monthly Fee": 891.00, "Month Lost": "APR"},
    {"Association Name": "Westoak Community Assn", "Monthly Fee": 918.00, "Month Lost": "APR"},
    {"Association Name": "Walden Pond Coweta County HOA", "Monthly Fee": 600.00, "Month Lost": "APR"},
    {"Association Name": "3660 Peachtree Road Condos", "Monthly Fee": 1359.56, "Month Lost": "APR"},
    {"Association Name": "Creekstone Village HOA", "Monthly Fee": 495.00, "Month Lost": "APR"},
    {"Association Name": "Walk at Heritage at Roswell Condo", "Monthly Fee": 162.75, "Month Lost": "APR"},
    {"Association Name": "River Crest NA", "Monthly Fee": 1150.00, "Month Lost": "MAY"},
    {"Association Name": "Paradise Retreat at Miramar Beach HOA  5-31-23", "Monthly Fee": 1600.00, "Month Lost": "MAY"},
    {"Association Name": "Avian Forest HOA", "Monthly Fee": 1315.00, "Month Lost": "MAY"},
    {"Association Name": "Champions View CA", "Monthly Fee": 964.00, "Month Lost": "MAY"},
    {"Association Name": "Chateau Royale HOA", "Monthly Fee": 625.00, "Month Lost": "MAY"},
    {"Association Name": "Evian Condo Assn", "Monthly Fee": 1550.00, "Month Lost": "MAY"},
    {"Association Name": "Cottages of Roswell OA", "Monthly Fee": 1668.60, "Month Lost": "MAY"},
    {"Association Name": "Portland Row CA", "Monthly Fee": 891.00, "Month Lost": "MAY"},
    {"Association Name": "Augusta Court", "Monthly Fee": 1320.00, "Month Lost": "MAY"},
    {"Association Name": "Beau Chene Estates POA", "Monthly Fee": 700.00, "Month Lost": "MAY"},
    {"Association Name": "Hedges Park HOA", "Monthly Fee": 972.00, "Month Lost": "MAY"},
    {"Association Name": "Woodmont Golf And Country Club CA", "Monthly Fee": 4280.00, "Month Lost": "MAY"},
    {"Association Name": "Prescott Ridge Condo", "Monthly Fee": 840.00, "Month Lost": "MAY"},
    {"Association Name": "Plantation Condo  6-1-23", "Monthly Fee": 1857.00, "Month Lost": "JUN"},
    {"Association Name": "Atlanta Georgetown Condo", "Monthly Fee": 2924.25, "Month Lost": "JUN"},
    {"Association Name": "Doss Ferry HOA", "Monthly Fee": 1833.00, "Month Lost": "JUN"},
    {"Association Name": "McCalla Trace OA", "Monthly Fee": 2000.00, "Month Lost": "JUN"},
    {"Association Name": "Winslow Parc", "Monthly Fee": 650.00, "Month Lost": "JUN"},
    {"Association Name": "505 On Fifth Master Assn", "Monthly Fee": 500.00, "Month Lost": "JUN"},
    {"Association Name": "505 on Fifth Residential Condo", "Monthly Fee": 500.00, "Month Lost": "JUN"},
    {"Association Name": "Sierra & Burlington Estates Oa", "Monthly Fee": 850.00, "Month Lost": "JUN"},
    {"Association Name": "Heritage Green HOA", "Monthly Fee": 708.75, "Month Lost": "JUN"},
    {"Association Name": "Brownstones at Habersham HOA", "Monthly Fee": 1585.42, "Month Lost": "JUN"},
    {"Association Name": "Rock Creek POA  6-30-23", "Monthly Fee": 3978.00, "Month Lost": "JUN"},
    {"Association Name": "Royal Cove", "Monthly Fee": 519.83, "Month Lost": "JUN"},
    {"Association Name": "Paces Green Community Assn", "Monthly Fee": 650.00, "Month Lost": "JUN"},
    {"Association Name": "Stillwater POA", "Monthly Fee": 432.00, "Month Lost": "JUN"},
    {"Association Name": "Chaparral OA", "Monthly Fee": 525.00, "Month Lost": "JUN"},
    {"Association Name": "Fox Run POA", "Monthly Fee": 995.00, "Month Lost": "JUN"},
    {"Association Name": "Bristol Square HOA", "Monthly Fee": 850.00, "Month Lost": "JUL"},
    {"Association Name": "Fairways II", "Monthly Fee": 1424.59, "Month Lost": "JUL"},
    {"Association Name": "Bridle Creek CA", "Monthly Fee": 900.00, "Month Lost": "JUL"},
    {"Association Name": "Poplar Preserve HOA", "Monthly Fee": 1242.00, "Month Lost": "JUL"},
    {"Association Name": "Chattahoochee Run CA", "Monthly Fee": 1640.25, "Month Lost": "JUL"},
    {"Association Name": "100 Bancroft COA", "Monthly Fee": 675.00, "Month Lost": "JUL"},
    {"Association Name": "Palms Condo Assn", "Monthly Fee": 1106.82, "Month Lost": "JUL"},
    {"Association Name": "Tropic Schooner", "Monthly Fee": 2779.00, "Month Lost": "JUL"},
    {"Association Name": "Townsend Place OA", "Monthly Fee": 825.00, "Month Lost": "JUL"},
    {"Association Name": "Tops'l Beach Manor", "Monthly Fee": 2800.00, "Month Lost": "JUL"},
    {"Association Name": "Middleton HOA", "Monthly Fee": 948.75, "Month Lost": "JUL"},
    {"Association Name": "Orchid Isles HOA", "Monthly Fee": 817.61, "Month Lost": "JUL"},
    {"Association Name": "Retreat at Bon Secour OA", "Monthly Fee": 995.00, "Month Lost": "AUG"},
    {"Association Name": "Villages of Pike Road HOA", "Monthly Fee": 600.00, "Month Lost": "AUG"},
    {"Association Name": "Lakeside at River Green HOA", "Monthly Fee": 850.00, "Month Lost": "AUG"},
    {"Association Name": "Retreat at River Green THA", "Monthly Fee": 750.00, "Month Lost": "AUG"},
    {"Association Name": "Preserve at Dove Creek HOA", "Monthly Fee": 702.00, "Month Lost": "AUG"},
    {"Association Name": "Roberts Cove HOA", "Monthly Fee": 995.00, "Month Lost": "AUG"},
    {"Association Name": "Weatherstone Park HOA", "Monthly Fee": 850.00, "Month Lost": "AUG"},
    {"Association Name": "Maynard Terrace TH", "Monthly Fee": 995.00, "Month Lost": "AUG"},
    {"Association Name": "Willow Pointe Owners Assn", "Monthly Fee": 600.00, "Month Lost": "AUG"},
    {"Association Name": "Sea Pines 1", "Monthly Fee": 477.50, "Month Lost": "AUG"},
    {"Association Name": "Beckham Place at Morningside CA", "Monthly Fee": 1625.00, "Month Lost": "SEP"},
    {"Association Name": "New Talley Station CA", "Monthly Fee": 891.00, "Month Lost": "SEP"},
    {"Association Name": "Flats At New Talley Station Condo", "Monthly Fee": 2054.40, "Month Lost": "SEP"},
    {"Association Name": "Flats at Eloise Condo", "Monthly Fee": 495.00, "Month Lost": "SEP"},
    {"Association Name": "Eloise at Grant Park CA", "Monthly Fee": 1183.00, "Month Lost": "SEP"},
    {"Association Name": "Park 108 Condo Assn", "Monthly Fee": 2000.00, "Month Lost": "SEP"},
    {"Association Name": "Summer Lake POA", "Monthly Fee": 695.00, "Month Lost": "SEP"},
    {"Association Name": "Cottages at Point Clear COA", "Monthly Fee": 1400.00, "Month Lost": "SEP"},
    {"Association Name": "Crystal Dunes OA", "Monthly Fee": 2121.60, "Month Lost": "SEP"},
    {"Association Name": "Blakeley Forest HOA", "Monthly Fee": 725.00, "Month Lost": "SEP"},
    {"Association Name": "Water Oak Estates CA", "Monthly Fee": 650.00, "Month Lost": "SEP"},
    {"Association Name": "Braselton Village CA", "Monthly Fee": 650.00, "Month Lost": "SEP"},
    {"Association Name": "Cottages of Portico COA", "Monthly Fee": 150.00, "Month Lost": "SEP"},
    {"Association Name": "Tropical Isle COA", "Monthly Fee": 1012.92, "Month Lost": "SEP"},
    {"Association Name": "Fairfield Pointe Village OA", "Monthly Fee": 350.00, "Month Lost": "SEP"},
    {"Association Name": "Charmont Estates HOA", "Monthly Fee": 250.00, "Month Lost": "SEP"},
    {"Association Name": "Liberty Lofts and Townhomes", "Monthly Fee": 3019.00, "Month Lost": "SEP"},
    {"Association Name": "Danbury Parc HOA", "Monthly Fee": 1601.00, "Month Lost": "SEP"},
    {"Association Name": "Rhodes Farm POA", "Monthly Fee": 715.00, "Month Lost": "SEP"},
    {"Association Name": "Oldetowne Condo", "Monthly Fee": 502.00, "Month Lost": "SEP"},
    {"Association Name": "Bella Vita Condo OA", "Monthly Fee": 2763.25, "Month Lost": "OCT"},
    {"Association Name": "Vista Gardens", "Monthly Fee": 534.00, "Month Lost": "OCT"},
    {"Association Name": "Saddlebrook CA", "Monthly Fee": 1228.09, "Month Lost": "OCT"},
    {"Association Name": "Theatre District Lofts Owners Assoc", "Monthly Fee": 712.00, "Month Lost": "OCT"},
    {"Association Name": "Cobblestone Creek CA", "Monthly Fee": 1775.00, "Month Lost": "OCT"},
    {"Association Name": "Sides Moreno Point West OA", "Monthly Fee": 1854.13, "Month Lost": "OCT"},
    {"Association Name": "The St Charles Condo", "Monthly Fee": 520.75, "Month Lost": "OCT"},
    {"Association Name": "Orchards of Big Creek", "Monthly Fee": 1500.00, "Month Lost": "OCT"},
    {"Association Name": "Dresden Square HOA", "Monthly Fee": 800.00, "Month Lost": "OCT"},
    {"Association Name": "Breakers East OA", "Monthly Fee": 2319.64, "Month Lost": "OCT"},
    {"Association Name": "Gayfer Court COA", "Monthly Fee": 450.00, "Month Lost": "OCT"},
    {"Association Name": "Heritage at Vinings NA", "Monthly Fee": 995.00, "Month Lost": "OCT"},
    {"Association Name": "Hampton Ridge HOA", "Monthly Fee": 560.39, "Month Lost": "NOV"},
    {"Association Name": "Commerce Row OA", "Monthly Fee": 600.00, "Month Lost": "NOV"},
    {"Association Name": "Cloister OA", "Monthly Fee": 2500.00, "Month Lost": "NOV"},
    {"Association Name": "Berkley Hills NA", "Monthly Fee": 1071.53, "Month Lost": "NOV"},
    {"Association Name": "Castle Pointe HillSide Commons HOA", "Monthly Fee": 1093.50, "Month Lost": "NOV"},
    {"Association Name": "Addies Place HOA", "Monthly Fee": 833.33, "Month Lost": "NOV"},
    {"Association Name": "Browns Mill Village Master CA", "Monthly Fee": 1338.00, "Month Lost": "NOV"},
    {"Association Name": "Eastwood Village", "Monthly Fee": 450.00, "Month Lost": "NOV"},
    {"Association Name": "Abbotts View HOA", "Monthly Fee": 541.17, "Month Lost": "NOV"},
    {"Association Name": "Carson Oaks HOA", "Monthly Fee": 1990.00, "Month Lost": "DEC"},
    {"Association Name": "Jade East Towers OA", "Monthly Fee": 2966.38, "Month Lost": "DEC"},
    {"Association Name": "Apple Pie Ridge HOA", "Monthly Fee": 521.00, "Month Lost": "DEC"},
    {"Association Name": "Graydon Buckhead Condo", "Monthly Fee": 1000.00, "Month Lost": "DEC"},
    {"Association Name": "Vickery Lake HOA", "Monthly Fee": 1200.00, "Month Lost": "DEC"},
    {"Association Name": "Centennial Commons HOA", "Monthly Fee": 1149.22, "Month Lost": "DEC"},
    {"Association Name": "Enclave at Park Ridge HOA", "Monthly Fee": 757.84, "Month Lost": "DEC"},
    {"Association Name": "Riverbrooke HOA", "Monthly Fee": 4672.00, "Month Lost": "DEC"},
    {"Association Name": "Churchill POA", "Monthly Fee": 1450.00, "Month Lost": "DEC"},
    {"Association Name": "Creek Park OA", "Monthly Fee": 1053.00, "Month Lost": "DEC"},
    {"Association Name": "Unison Townhomes Condo Assn", "Monthly Fee": 936.00, "Month Lost": "DEC"},
    {"Association Name": "Brighton Landing HOA", "Monthly Fee": 350.00, "Month Lost": "DEC"},
    {"Association Name": "Cove Condominium", "Monthly Fee": 936.00, "Month Lost": "DEC"},
    {"Association Name": "Dunwoody-Woodlands Condo Assn", "Monthly Fee": 1000.25, "Month Lost": "DEC"},
    {"Association Name": "Greenwood Lofts Condo Assn", "Monthly Fee": 954.00, "Month Lost": "DEC"},
    {"Association Name": "Marbella Condo", "Monthly Fee": 1809.50, "Month Lost": "DEC"},
    {"Association Name": "Marbella Master Assoc", "Monthly Fee": 548.87, "Month Lost": "DEC"},
    {"Association Name": "Kingston Gate HOA", "Monthly Fee": 1458.33, "Month Lost": "DEC"},
    {"Association Name": "Winship Farms HOA", "Monthly Fee": 595.00, "Month Lost": "DEC"},
    {"Association Name": "Calusa Bay HOA", "Monthly Fee": 1196.37, "Month Lost": "DEC"},
    {"Association Name": "Wieuca Overlook HOA", "Monthly Fee": 891.41, "Month Lost": "DEC"},
    {"Association Name": "Tuscan Ridge HOA", "Monthly Fee": 995.00, "Month Lost": "DEC"},
    {"Association Name": "Lafrance Street Lofts Condo", "Monthly Fee": 2495.00, "Month Lost": "DEC"},
    {"Association Name": "Kokomo Kove OA", "Monthly Fee": 533.00, "Month Lost": "DEC"},
    {"Association Name": "Walton Plantation Master", "Monthly Fee": 1291.67, "Month Lost": "DEC"}

]

    # list = []
    # for record in records :
    #     property = Property.objects.filter(nick_name__icontains=record['Association Name']).first() 
    #     if property :
    #         print(property.name, property.id)   
    #     else :
    #         list.append(record['Association Name'])  

    # print(list)   



    # list = []
    # for record in records :
    #     queryset = PropertyAssignment.objects.filter(property__nick_name__icontains=record['Association Name'], active=True).last()
    #     if queryset :
    #         queryset.end_date = ""
    # print(list)        
    
    
    
    list = []

    for record in records :
        if record["Month Lost"] == "JAN" :
            date = "2023-01-31"
        elif record["Month Lost"] == "FEB" :
            date = "2023-02-28"
        elif record["Month Lost"] == "MAR" :
            date = "2023-03-31"
        elif record["Month Lost"] == "APR" :
            date = "2023-04-30"
        elif record["Month Lost"] == "MAY" :
            date = "2023-05-31"
        elif record["Month Lost"] == "JUN" :
            date = "2023-06-30"
        elif record["Month Lost"] == "JUL" :
            date = "2023-07-31"
        elif record["Month Lost"] == "AUG" :
            date = "2023-08-31"
        elif record["Month Lost"] == "SEP" :
            date = "2023-09-30"
        elif record["Month Lost"] == "OCT" :
            date = "2023-10-31"
        elif record["Month Lost"] == "NOV" :
            date = "2023-11-30"
        elif record["Month Lost"] == "DEC" :
            date = "2023-12-31"


        property = Property.objects.filter(nick_name__icontains=record['Association Name']).first()
        
        if property :
            queryset = PropertyAssignment.objects.filter(property__nick_name__icontains=record['Association Name']).last()
            if queryset :
                queryset.end_date = date
                queryset.active = False
                queryset.save()
        
        else :
            list.append(record)
    print(list)   

    





def lost_data2024() :
    records = [
    {"Association Name": "Tivoli By The Sea II", "Monthly Fee": 931.50, "Month Lost": "JAN", "manager": "Ashley Nohrenberg", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Commons at Spring Hill HOA", "Monthly Fee": 1550.00, "Month Lost": "JAN", "manager": "Ford Pope", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Pirates' Bay Marina", "Monthly Fee": 325.00, "Month Lost": "JAN", "manager": "Dina Rosenau", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Magnolia Bay at Sandestin HOA", "Monthly Fee": 1100.00, "Month Lost": "FEB", "manager": "Melissa Degolier", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Highland Parks At Blue Mountain Beach Oa", "Monthly Fee": 2415.00, "Month Lost": "FEB", "manager": "Kim Gordon", "division_manager": "Robyn Hicks"},
    {"Association Name": "Cascade Professional Park", "Monthly Fee": 899.56, "Month Lost": "FEB", "manager": "Skye Traylor", "division_manager": "Robin Cuson"},
    {"Association Name": "Tannehill Preserve OA", "Monthly Fee": 2300.00, "Month Lost": "FEB", "manager": "Kim Kilgo", "division_manager": "Stephanie Panagiotides"},
    {"Association Name": "Highland Park At The Highlands Oa", "Monthly Fee": 475.00, "Month Lost": "FEB", "manager": "Wendy Arnold", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Hammonds Ferry NA", "Monthly Fee": 766.80, "Month Lost": "FEB", "manager": "Melissa Sutton", "division_manager": "Eric Behning"},
    {"Association Name": "Jubilee Farms OA", "Monthly Fee": 3875.00, "Month Lost": "FEB", "manager": "Jamie Albin", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Woodlands HOA", "Monthly Fee": 4570.20, "Month Lost": "FEB", "manager": "Phillip Harper", "division_manager": "Donald Olds"},
    {"Association Name": "Woodlands Court HOA", "Monthly Fee": 367.50, "Month Lost": "FEB", "manager": "Phillip Harper", "division_manager": "Donald Olds"},
    {"Association Name": "Woodland Views THA", "Monthly Fee": 656.25, "Month Lost": "FEB", "manager": "Phillip Harper", "division_manager": "Donald Olds"},
    {"Association Name": "Riversong Unit Owners", "Monthly Fee": 1032.00, "Month Lost": "FEB", "manager": "Patricia Brown", "division_manager": "Kristle Steinberg"},
    {"Association Name": "Hermitage Springs Estates HOA", "Monthly Fee": 1390.00, "Month Lost": "FEB", "manager": "Lisa Johnson", "division_manager": "Robyn Hicks"},
    {"Association Name": "Lanier Springs HOA", "Monthly Fee": 2002.88, "Month Lost": "FEB", "manager": "Ioana Fields", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Bluffs Community Assoc", "Monthly Fee": 491.33, "Month Lost": "FEB", "manager": "Jennifer Mortimer", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Briarcliff Commons CA", "Monthly Fee": 1458.33, "Month Lost": "FEB", "manager": "Gina Stubbs", "division_manager": "Nia Terry-Childs"},
    {"Association Name": "Stillwater Master POA", "Monthly Fee": 1850.00, "Month Lost": "FEB", "manager": "Wendy Arnold", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Oxley CA", "Monthly Fee": 995.00, "Month Lost": "MAR", "manager": "Jennifer Phillips", "division_manager": "Nia Terry-Childs"},
    {"Association Name": "Flats at Oxley Condo", "Monthly Fee": 995.00, "Month Lost": "MAR", "manager": "Jennifer Phillips", "division_manager": "Nia Terry-Childs"},
    {"Association Name": "Parkway Villages HOA", "Monthly Fee": 995.00, "Month Lost": "MAR", "manager": "Sheila Bertin", "division_manager": "Nia Terry-Childs"},
    {"Association Name": "Northshore At The Golf Club Of Georgia HOA", "Monthly Fee": 1440.01, "Month Lost": "MAR", "manager": "Patricia Brown", "division_manager": "Kristle Steinberg"},
    {"Association Name": "Mill Park HOA", "Monthly Fee": 2202.90, "Month Lost": "MAR", "manager": "Erica Sullivan", "division_manager": "Robyn Hicks"},
    {"Association Name": "Williamsburg Square Townhomes HOA", "Monthly Fee": 1062.00, "Month Lost": "MAR", "manager": "Noah Steinberg", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Escada Block A HOA", "Monthly Fee": 1868.33, "Month Lost": "MAR", "manager": "Shea Garrett", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Waterside at Peachtree Condos", "Monthly Fee": 746.00, "Month Lost": "MAR", "manager": "Eric Jerral", "division_manager": "Robin Cuson"},
    {"Association Name": "Gates at Luberon HOA", "Monthly Fee": 550.00, "Month Lost": "MAR", "manager": "Noah Steinberg", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Cambrian Wood Condo", "Monthly Fee": 1550.00, "Month Lost": "MAR", "manager": "Tristan Herbert", "division_manager": "Stephanie Panagiotides"},
    {"Association Name": "Eagle Point Landing HOA", "Monthly Fee": 532.00, "Month Lost": "MAR", "manager": "Patricia Brown", "division_manager": "Kristle Steinberg"},
    {"Association Name": "James Creek Townhome Assoc", "Monthly Fee": 1040.00, "Month Lost": "MAR", "manager": "Jonathan Groff", "division_manager": "Bodie Brown"},
    {"Association Name": "Red Oak Estates HOA", "Monthly Fee": 459.00, "Month Lost": "MAR", "manager": "Katie Wiernek", "division_manager": "Elysia Bonner"},
    {"Association Name": "Edgewater Beach OA", "Monthly Fee": 3600.00, "Month Lost": "MAR", "manager": "Jeff Cresse", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Village Creek HOA", "Monthly Fee": 906.00, "Month Lost": "APR", "manager": "Noah Steinberg", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Primland OA", "Monthly Fee": 850.00, "Month Lost": "APR", "manager": "Wendy Arnold", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Summer Salt OA", "Monthly Fee": 750.00, "Month Lost": "APR", "manager": "Ed McManus", "division_manager": "Jennie Smallwood"},
    {"Association Name": "870 Inman Residential Condo", "Monthly Fee": 0.00, "Month Lost": "APR", "manager": "Chelsea LeMieux", "division_manager": "Yash sharma"},
    {"Association Name": "870 Inman Master Condo", "Monthly Fee": 1645.67, "Month Lost": "APR", "manager": "Chelsea LeMieux", "division_manager": "Yash sharma"},
    {"Association Name": "Stephens Point HOA", "Monthly Fee": 1540.00, "Month Lost": "APR", "manager": "Mia Ballard", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Olympia Park HOA", "Monthly Fee": 600.00, "Month Lost": "APR", "manager": "Skye Traylor", "division_manager": "Robin Cuson"},
    {"Association Name": "Pendergrass Glen HOA", "Monthly Fee": 875.00, "Month Lost": "APR", "manager": "Candis Brown", "division_manager": "Kristle Steinberg"},
    {"Association Name": "Princeton Place at Wiggins Bay Condo Two", "Monthly Fee": 637.50, "Month Lost": "APR", "manager": "Tammy Bennetts", "division_manager": "Robyn Hicks"},
    {"Association Name": "Inman Park Village Lofts Condo", "Monthly Fee": 3500.00, "Month Lost": "APR", "manager": "Chelsea LeMieux", "division_manager": "Yash sharma"},
    {"Association Name": "Somerset House Condo", "Monthly Fee": 1095.00, "Month Lost": "APR", "manager": "Darrelle Hughes", "division_manager": "Stephanie Panagiotides"},
    {"Association Name": "Anchorage Drive Condo", "Monthly Fee": 1600.00, "Month Lost": "MAY", "manager": "Tim Disler", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Villas At St Charles POA", "Monthly Fee": 1500.00, "Month Lost": "MAY", "manager": "Wendy Arnold", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Seasons at Pendergrass CA", "Monthly Fee": 1122.58, "Month Lost": "MAY", "manager": "Candis Brown", "division_manager": "Kristle Steinberg"},
    {"Association Name": "Vinings Parc East TH Assn", "Monthly Fee": 875.50, "Month Lost": "MAY", "manager": "Sara Miller", "division_manager": "Elysia Bonner"},
    {"Association Name": "Greenway Park OA", "Monthly Fee": 1461.05, "Month Lost": "MAY", "manager": "Julie Johnson", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "La France Street Homeowners Association Inc", "Monthly Fee": 515.00, "Month Lost": "MAY", "manager": "Chris Blake", "division_manager": "Eric Behning"},
    {"Association Name": "Georgian Manor Condo", "Monthly Fee": 1135.00, "Month Lost": "MAY", "manager": "Keith Roberts", "division_manager": "Bodie Brown"},
    {"Association Name": "Rivermoore Park CA", "Monthly Fee": 2778.12, "Month Lost": "MAY", "manager": "Ashley Grannum", "division_manager": "Eric Behning"},
    {"Association Name": "River Plantation Section Four", "Monthly Fee": 2470.33, "Month Lost": "MAY", "manager": "Rebecca Lee", "division_manager": "Robyn Hicks"},
    {"Association Name": "Richmond Condo Assn", "Monthly Fee": 1500.00, "Month Lost": "MAY", "manager": "Eric Behning", "division_manager": "Eric Behning"},
    {"Association Name": "Stoneybrook HOA", "Monthly Fee": 1024.83, "Month Lost": "JUN", "manager": "Eric Behning", "division_manager": "Eric Behning"},
    {"Association Name": "Destiny East OA", "Monthly Fee": 3000.00, "Month Lost": "JUN", "manager": "Eloisa Rivera", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Mansie Park CA", "Monthly Fee": 926.64, "Month Lost": "JUN", "manager": "Memrie Creswell", "division_manager": "Kristle Steinberg"},
    {"Association Name": "Cove at Vinings Estates TH", "Monthly Fee": 1334.92, "Month Lost": "JUN", "manager": "Eric Jerral", "division_manager": "Robin Cuson"},
    {"Association Name": "Arnold Place", "Monthly Fee": 367.50, "Month Lost": "JUN", "manager": "Susan Anderson", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Mill Park Condo Assn", "Monthly Fee": 1850.00, "Month Lost": "JUN", "manager": "Rachel Bryant", "division_manager": "Bodie Brown"},
    {"Association Name": "Century Lofts Condos", "Monthly Fee": 962.35, "Month Lost": "JUN", "manager": "Skye Traylor", "division_manager": "Robin Cuson"},
    {"Association Name": "Estuary OA", "Monthly Fee": 1449.00, "Month Lost": "JUN", "manager": "Shea Garrett", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Shore Acres OA", "Monthly Fee": 550.00, "Month Lost": "JUN", "manager": "Ed McManus", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Towns at Breton Ridge HOA", "Monthly Fee": 1250.00, "Month Lost": "JUL", "manager": "Catherine Campbell", "division_manager": "Elysia Bonner"},
    {"Association Name": "Villa Royale Condo", "Monthly Fee": 459.00, "Month Lost": "JUL", "manager": "Kim Salvatore", "division_manager": "Robin Cuson"},
    {"Association Name": "Seascape, Phase Two, Assoc", "Monthly Fee": 1961.20, "Month Lost": "AUG", "manager": "Michelle Powell", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Cameron Glen HOA", "Monthly Fee": 651.00, "Month Lost": "AUG", "manager": "Brandi Ogburn", "division_manager": "Eric Behning"},
    {"Association Name": "Dunhill at Sandy Springs Condo", "Monthly Fee": 927.00, "Month Lost": "AUG", "manager": "Elaine Caffrey", "division_manager": "Kristle Steinberg"},
    {"Association Name": "Creekside Estates OA", "Monthly Fee": 500.00, "Month Lost": "AUG", "manager": "Ford Pope", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Jefferson Township OA", "Monthly Fee": 606.67, "Month Lost": "SEP", "manager": "Memrie Creswell", "division_manager": "Kristle Steinberg"},
    {"Association Name": "Winfield HOA", "Monthly Fee": 650.00, "Month Lost": "SEP", "manager": "Melody Daniel", "division_manager": "Eric Behning"},
    {"Association Name": "Piedmont Park West Loft Condo", "Monthly Fee": 995.00, "Month Lost": "SEP", "manager": "James Reid", "division_manager": "Eric Behning"},
    {"Association Name": "Magnolia Bay Estates OA", "Monthly Fee": 1500.00, "Month Lost": "SEP", "manager": "Shea Garrett", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Woodlands Condo  9-30-24", "Monthly Fee": 2343.25, "Month Lost": "SEP", "manager": "Chris Blake", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Wyndham Park CA", "Monthly Fee": 927.00, "Month Lost": "SEP", "manager": "Ashley Stephenson", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Fox Hollow POA", "Monthly Fee": 675.00, "Month Lost": "OCT", "manager": "Rick Arnold", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Pirates' Bay CA", "Monthly Fee": 3000.00, "Month Lost": "OCT", "manager": "Dina Rosenau", "division_manager": "Julie Johnson"},
    {"Association Name": "Lodges at Steelwood Condo", "Monthly Fee": 550.00, "Month Lost": "OCT", "manager": "Susan Anderson", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Park Place South HOA", "Monthly Fee": 1338.00, "Month Lost": "OCT", "manager": "Kevin Federico", "division_manager": "Robin Cuson"},
    {"Association Name": "Inman Park Village Master Assn", "Monthly Fee": 1300.50, "Month Lost": "OCT", "manager": "Deana Byrd", "division_manager": "Paige Perkins"},
    {"Association Name": "Ashford Condo  11-30-24", "Monthly Fee": 2100.00, "Month Lost": "NOV", "manager": "Brandon Brinsom", "division_manager": "Elysia Bonner"},
    {"Association Name": "Gates Of Braselton CA", "Monthly Fee": 850.00, "Month Lost": "NOV", "manager": "Robin Thurmond", "division_manager": "Eric Behning"},
    {"Association Name": "Evergreen CA", "Monthly Fee": 2291.75, "Month Lost": "NOV", "manager": "Brandi Ogburn", "division_manager": "Jacqueline Cress"},
    {"Association Name": "River Oaks Community Assn", "Monthly Fee": 550.00, "Month Lost": "NOV", "manager": "Kim Salvatore", "division_manager": "Robin Cuson"},
    {"Association Name": "Durand Mill CA", "Monthly Fee": 730.00, "Month Lost": "DEC", "manager": "Jennifer Brown", "division_manager": "Jacqueline Cress"},
    {"Association Name": "St Louis Lofts COA", "Monthly Fee": 800.00, "Month Lost": "DEC", "manager": "Ford Pope", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Natures Trail POA", "Monthly Fee": 600.00, "Month Lost": "DEC", "manager": "Ford Pope", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Willow Creek Swim and Tennis", "Monthly Fee": 800.00, "Month Lost": "DEC", "manager": "Sally Mooney", "division_manager": "Eric Behning"},
    {"Association Name": "Lakeview Townhomes Condo", "Monthly Fee": 1421.00, "Month Lost": "DEC", "manager": "Catherine Campbell", "division_manager": "Jacqueline Cress"},
    {"Association Name": "Heritage Oaks Condo", "Monthly Fee": 2315.00, "Month Lost": "DEC", "manager": "Jenna Baadshaug", "division_manager": "Bodie Brown"},
    {"Association Name": "Cityscapes Condo Assn", "Monthly Fee": 1080.00, "Month Lost": "DEC", "manager": "Ashley Savoy", "division_manager": "Eric Behning"},
    {"Association Name": "Deerhaven Ca", "Monthly Fee": 1650.00, "Month Lost": "DEC", "manager": "Jeffrey Gaines", "division_manager": "Marc Lewchuck"},
    {"Association Name": "Ashford Lake Condo Assn", "Monthly Fee": 1228.33, "Month Lost": "DEC", "manager": "Shaunta Peebles", "division_manager": "Elysia Bonner"},
    {"Association Name": "Walk At Legacy Condo", "Monthly Fee": 1022.60, "Month Lost": "DEC", "manager": "Adrea Dimmock", "division_manager": "Elysia Bonner"},
    {"Association Name": "Ponce At Virginia Highlands Condo", "Monthly Fee": 1024.00, "Month Lost": "DEC", "manager": "Jonathan Groff", "division_manager": "Bodie Brown"},
    {"Association Name": "Bella Riva Condo", "Monthly Fee": 1400.00, "Month Lost": "DEC", "manager": "Ashley Nohrenberg", "division_manager": "Ashley Nohrenberg"},
    {"Association Name": "Churchill Downs COA", "Monthly Fee": 1050.00, "Month Lost": "DEC", "manager": "Rick Arnold", "division_manager": "Jennie Smallwood"},
    {"Association Name": "Seascape, Phase Three Assoc", "Monthly Fee": 1916.67, "Month Lost": "DEC", "manager": "Ashley Nohrenberg", "division_manager": "Ashley Nohrenberg"}
]
    
    # list = []
    # for record in records :
    #     property = Property.objects.filter(nick_name__icontains=record['Association Name']).first() 
    #     if property :
    #         print(property.name, property.id)   
    #     else :
    #         list.append(record['Association Name'])  

    # print(list)     

    # list = []
    # for name in records : 
    #     employee = Employee.objects.filter(full_name=name['manager']).first()
    #     if not employee :
    #         list.append(name['manager'])

    #     employee = Employee.objects.filter(full_name=name['division_manager']).first()
    #     if not employee :
    #         list.append(name['division_manager'])    
    # print(list)       

    list = []

    for record in records :
        if record["Month Lost"] == "JAN" :
            date = "2024-01-31"
        elif record["Month Lost"] == "FEB" :
            date = "2024-02-28"
        elif record["Month Lost"] == "MAR" :
            date = "2024-03-31"
        elif record["Month Lost"] == "APR" :
            date = "2024-04-30"
        elif record["Month Lost"] == "MAY" :
            date = "2024-05-31"
        elif record["Month Lost"] == "JUN" :
            date = "2024-06-30"
        elif record["Month Lost"] == "JUL" :
            date = "2024-07-31"
        elif record["Month Lost"] == "AUG" :
            date = "2024-08-31"
        elif record["Month Lost"] == "SEP" :
            date = "2024-09-30"
        elif record["Month Lost"] == "OCT" :
            date = "2024-10-31"
        elif record["Month Lost"] == "NOV" :
            date = "2024-11-30"
        elif record["Month Lost"] == "DEC" :
            date = "2024-12-31"


        property = Property.objects.filter(nick_name__icontains=record['Association Name']).first()
        
        if property :
            queryset = PropertyAssignment.objects.filter(property__nick_name__icontains=record['Association Name']).last()
            if queryset :
                queryset.end_date = date
                queryset.active = False
                queryset.save()

            # fee_obj = PropertyManagementFee.objects.filter(property=property).first()
            # if fee_obj :
            #     fee_obj.monthly_fee = record['Monthly Fee']    
            #     fee_obj.save()
            # else :
            #     PropertyManagementFee.objects.create(property=property, monthly_fee=record['Monthly Fee'])


            property_manager = Employee.objects.filter(full_name=record['manager']).first()    
            division_manager = Employee.objects.filter(full_name=record['division_manager']).first()	    
            regional_manager = Employee.objects.filter(full_name="Will Stanley").first()

            LostProperty.objects.create(property=property, property_manager=property_manager, division_manager=division_manager, regional_director=regional_manager, date=date, monthly_fee=record['Monthly Fee'])		
        
        else :
            list.append(record)

    print(list)        

    

def lost_data2025() :
    records = [
    {
        "Association Name": "Tracery OA",
        "Manager": "Joseph Marzella",
        "Division Manager": "Jennie Smallwood",
        "Monthly Fee": 500.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Central Park Lofts Condo",
        "Manager": "Kim Salvatore",
        "Division Manager": "Robin Cuson",
        "Monthly Fee": 1001.67,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Wilkins Creek Estates POA",
        "Manager": "Rick Arnold",
        "Division Manager": "Jennie Smallwood",
        "Monthly Fee": 500.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Circle at Steelwood COA",
        "Manager": "Rick Arnold",
        "Division Manager": "Jennie Smallwood",
        "Monthly Fee": 350.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Westchester Place HOA",
        "Manager": "Shaunta Peebles",
        "Division Manager": "Kristle Steinberg",
        "Monthly Fee": 895.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "ABC Property OA   1-31-25",
        "Manager": "Rosemary Riccio",
        "Division Manager": "Rosemary Riccio",
        "Monthly Fee": 525.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Beacon at 97th Avenue",
        "Manager": "Rosemary Riccio",
        "Division Manager": "Rosemary Riccio",
        "Monthly Fee": 525.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Park Central OA   1-31-25",
        "Manager": "Rosemary Riccio",
        "Division Manager": "Rosemary Riccio",
        "Monthly Fee": 525.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Beacon Lakes POA",
        "Manager": "Rosemary Riccio",
        "Division Manager": "Rosemary Riccio",
        "Monthly Fee": 525.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Beacon Industrial Park   1-31-25",
        "Manager": "Rosemary Riccio",
        "Division Manager": "Rosemary Riccio",
        "Monthly Fee": 525.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Beacon Centre Master Assn   1-31-25",
        "Manager": "Rosemary Riccio",
        "Division Manager": "Rosemary Riccio",
        "Monthly Fee": 525.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "South Holiday Business Center OA",
        "Manager": "Beth Cairo",
        "Division Manager": "Ashley Nohrenberg",
        "Monthly Fee": 500.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Haygood Meadow HOA",
        "Manager": "Adrea Dimmock",
        "Division Manager": "Elysia Bonner",
        "Monthly Fee": 995.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Huntington Unit Owners",
        "Manager": "Erica Coles",
        "Division Manager": "Jacqueline Cress",
        "Monthly Fee": 1690.75,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Heather Terrace POA",
        "Manager": "Wendy Arnold",
        "Division Manager": "Jennie Smallwood",
        "Monthly Fee": 750.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Westbury NA",
        "Manager": "Sylwia Murdock",
        "Division Manager": "Robin Cuson",
        "Monthly Fee": 895.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Live Oak Estates",
        "Manager": "Wendy Arnold",
        "Division Manager": "Jennie Smallwood",
        "Monthly Fee": 500.00,
        "Month Lost": "JAN"
    },
    {
        "Association Name": "Quail Landing HOA",
        "Manager": "Wendy Arnold",
        "Division Manager": "Jennie Smallwood",
        "Monthly Fee": 500.00,
        "Month Lost": "FEB"
    },
    {
        "Association Name": "Peachtree-Andrews Condo",
        "Manager": "Brandi Ogburn",
        "Division Manager": "Jacqueline Cress",
        "Monthly Fee": 995.00,
        "Month Lost": "FEB"
    },
    {
        "Association Name": "Highland Villa HOA",
        "Manager": "Erica Sullivan",
        "Division Manager": "Dawn Hardiman",
        "Monthly Fee": 825.00,
        "Month Lost": "FEB"
    },
    {
        "Association Name": "Vinings Overlook TH",
        "Manager": "Adrea Dimmock",
        "Division Manager": "Elysia Bonner",
        "Monthly Fee": 1300.00,
        "Month Lost": "FEB"
    },
    {
        "Association Name": "Reserve Association Inc  2-28-25",
        "Manager": "Rosalyn Olivares",
        "Division Manager": "Eric Behning",
        "Monthly Fee": 651.69,
        "Month Lost": "FEB"
    },
    {
        "Association Name": "Sutton Pines Condo",
        "Manager": "Audra Philidor",
        "Division Manager": "Nia Terry-Childs",
        "Monthly Fee": 1474.59,
        "Month Lost": "FEB"
    }
    ]

    # list = []
    # for record in records :
    #     property = Property.objects.filter(nick_name__icontains=record['Association Name']).first() 
    #     if property :
    #         print(property.name, property.id)   
    #     else :
    #         list.append(record['Association Name'])  

    # print(list)     

    # list = []
    # for name in records : 
    #     employee = Employee.objects.filter(full_name=name['Manager']).first()
    #     if not employee :
    #         list.append(name['Manager'])

    #     employee = Employee.objects.filter(full_name=name['Division Manager']).first()
    #     if not employee :
    #         list.append(name['Division Manager'])    
    # print(list)       

    list = []

    for record in records :
        if record["Month Lost"] == "JAN" :
            date = "2025-01-31"
        elif record["Month Lost"] == "FEB" :
            date = "2025-02-28"
        elif record["Month Lost"] == "MAR" :
            date = "2025-03-31"


        property = Property.objects.filter(nick_name__icontains=record['Association Name']).first()
        
        if property :
            queryset = PropertyAssignment.objects.filter(property__nick_name__icontains=record['Association Name']).last()
            if queryset :
                queryset.end_date = date
                queryset.active = False
                queryset.save()

            property_manager = Employee.objects.filter(full_name=record['Manager']).first()    
            division_manager = Employee.objects.filter(full_name=record['Division Manager']).first()	    
            regional_manager = Employee.objects.filter(full_name="Will Stanley").first()

            LostProperty.objects.create(property=property, property_manager=property_manager, division_manager=division_manager, regional_director=regional_manager, date=date, monthly_fee=record['Monthly Fee'])		
        
        else :
            list.append(record)

    print(list)        





def lost_march2025() :
    records = [
    {"code": 2623, "Association Name": "Bucks Run Reserve Homeowners' Association, Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 1095.0, "Month Lost": "MAR"},
    {"code": 2174, "Association Name": "Condo Commons Area", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 309.75, "Month Lost": "MAR"},
    {"code": 2176, "Association Name": "Courtwood, Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 545.92, "Month Lost": "MAR"},
    {"code": 2181, "Association Name": "Henderson Creek Village Condominium Association, Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 505.58, "Month Lost": "MAR"},
    {"code": 2620, "Association Name": "Naples Sunrise, Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 995.0, "Month Lost": "MAR"},
    {"code": 2213, "Association Name": "Naples Sunrise IV Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 751.66, "Month Lost": "MAR"},
    {"code": 2192, "Association Name": "Riviera Club Condominium Association Of Naples, Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 637.0, "Month Lost": "MAR"},
    {"code": 2337, "Association Name": "SoCe Flats Condominium Association, Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 654.17, "Month Lost": "MAR"},
    {"code": 2338, "Association Name": "SoCe Flats Master Association, Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 656.25, "Month Lost": "MAR"},
    {"code": 2204, "Association Name": "Wedgmont, Inc.", 'Manager': 'Kathryn Geiman', 'Division Manager': 'Robyn Hicks', 'Monthly Fee': 674.08, "Month Lost": "MAR"},
    {"code": 412, "Association Name": "Ardsley Park Community Association", 'Manager': 'Jennifer Mortimer', 'Division Manager': 'Marc Lewchuck', 'Monthly Fee': 619.66, "Month Lost": "MAR"},
    {"code": 1840, "Association Name": "Walden Park Community Association Inc.", 'Manager': 'Deana Byrd', 'Division Manager': 'Nia Terry-Childs', 'Monthly Fee': 1602.0, "Month Lost": "MAR"},
    {"code": 875, "Association Name": "Windgate Homeowners Association Inc."}
    ]

    # list = []
    # for record in records :
    #     property = Property.objects.filter(property_code=record['code']).first() 
    #     if property :
    #         print(property.name, property.id)   
    #     else :
    #         list.append(record['Association Name'])  

    # print(list)  

    # list = []
    # list2 = []
    # for record in records :
    #     queryset = PropertyAssignment.objects.filter(property__property_code=record['code']).last()
    #     if queryset :
    #         data = {"Manager" : queryset.property_manager.full_name, "Division Manager" : queryset.division_manager.full_name}
    #         print(data, queryset.id)
    #     else :
    #         list2.append(record)

    # print(list2)     

    # list = []
    # for record in records :
    #     queryset = PropertyManagementFeeRecord.objects.filter(property__property_code=record['code']).last()
    #     if queryset :
    #         data = {"Monthly Fee" : float(queryset.monthly_fee)}
    #         print(data, queryset.id)
    #     else :
    #         list.append(record)

    # print(list)          

    list = []

    for record in records :
        
        date = "2025-03-31"

        property = Property.objects.filter(property_code=record['code']).first()
        
        if property :
            queryset = PropertyAssignment.objects.filter(property=property).last()
            if queryset :
                queryset.end_date = date
                queryset.active = False
                queryset.save()

            property_manager = Employee.objects.filter(full_name=record['Manager']).first()    
            division_manager = Employee.objects.filter(full_name=record['Division Manager']).first()	    
            regional_manager = Employee.objects.filter(full_name="Will Stanley").first()

            LostProperty.objects.create(property=property, property_manager=property_manager, division_manager=division_manager, regional_director=regional_manager, date=date, monthly_fee=record['Monthly Fee'])		
        
        else :
            list.append(record)

    print(list)        

