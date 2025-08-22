from accounts.models import *
from property_management.models import *
from django.contrib.gis.geos import Point
from django.db.models import F, ExpressionWrapper, IntegerField, Case, When, Sum, Q, DecimalField, Value
from django.db.models.functions import Coalesce
from django.db.models import Count



def insert_location() :
    data = [
        # {"latitude": 33.7490, "longitude": -84.3880},  # Downtown Atlanta
        # {"latitude": 33.7486, "longitude": -84.3915},  # Georgia State Capitol
        # {"latitude": 33.7530, "longitude": -84.3940},  # Mercedes-Benz Stadium
        # {"latitude": 33.7629, "longitude": -84.3935},  # Georgia Aquarium
        # {"latitude": 33.7715, "longitude": -84.3884},  # Fox Theatre
        # {"latitude": 33.7851, "longitude": -84.3738},  # Piedmont Park
        # {"latitude": 33.7938, "longitude": -84.3915},  # Atlantic Station
        # {"latitude": 33.8101, "longitude": -84.2617},  # DeKalb Farmers Market
        # {"latitude": 33.6303, "longitude": -84.3763},  # Atlanta Farmers Market
        # {"latitude": 33.7862, "longitude": -84.4133},  # Westside Market
        # {"latitude": 33.7509, "longitude": -84.3902},  # CNN Center
        # {"latitude": 33.7537, "longitude": -84.3863},  # Underground Atlanta
        # {"latitude": 33.7586, "longitude": -84.3733},  # MLK Jr. National Historical Park
        # {"latitude": 33.7644, "longitude": -84.3952},  # World of Coca-Cola
        # {"latitude": 33.7153, "longitude": -84.2531},  # Stone Mountain Park
        # {"latitude": 33.8691, "longitude": -84.3356},  # Perimeter Mall
        # {"latitude": 33.9174, "longitude": -84.3796},  # Roswell Historic District
        # {"latitude": 33.9391, "longitude": -84.5190},  # Marietta Square
        # {"latitude": 33.7748, "longitude": -84.2963},  # Decatur Square
        # {"latitude": 33.7475, "longitude": -84.4337},  # West End
        # {"latitude": 33.7006, "longitude": -84.3511},  # Hapeville
        # {"latitude": 33.8444, "longitude": -84.4741},  # Smyrna Market Village
        # {"latitude": 33.7578, "longitude": -84.4111},  # Georgia Tech Campus
        # {"latitude": 33.7842, "longitude": -84.4074},  # Howell Station
        # {"latitude": 33.8763, "longitude": -84.4565},  # Vinings
        # {"latitude": 33.8804, "longitude": -84.4683},  # Cumberland
        # {"latitude": 33.7732, "longitude": -84.3650},  # Little Five Points
        # {"latitude": 33.7537, "longitude": -84.3121},  # East Atlanta Village
        # {"latitude": 33.7393, "longitude": -84.3187},  # Kirkwood
        # {"latitude": 33.7243, "longitude": -84.3811},  # Oakland City
        # {"latitude": 33.6942, "longitude": -84.5304},  # College Park
        # {"latitude": 33.6897, "longitude": -84.4413},  # East Point
        # {"latitude": 33.7690, "longitude": -84.5666},  # Mableton
        # {"latitude": 33.8643, "longitude": -84.6003},  # Kennesaw
        # {"latitude": 33.9786, "longitude": -84.4394},  # Woodstock
        # {"latitude": 34.0179, "longitude": -84.3736},  # Alpharetta
        # {"latitude": 33.9600, "longitude": -83.3779},  # Athens
        # {"latitude": 34.0866, "longitude": -84.2941},  # Cumming
        # {"latitude": 34.1083, "longitude": -84.0377},  # Gainesville
        # {"latitude": 34.2315, "longitude": -84.1582},  # Dawsonville
        # {"latitude": 34.3306, "longitude": -83.8403},  # Jefferson
        # {"latitude": 34.4984, "longitude": -83.9857},  # Dahlonega
        # {"latitude": 34.6259, "longitude": -84.1907},  # Ellijay
        # {"latitude": 34.7303, "longitude": -84.4838},  # Blue Ridge
        # {"latitude": 34.7722, "longitude": -84.9690},  # Dalton
        # {"latitude": 34.9524, "longitude": -85.2590},  # Chattanooga, TN
        # {"latitude": 34.8824, "longitude": -85.5245},  # Lookout Mountain
        # {"latitude": 33.6466, "longitude": -84.4497},  # Forest Park
        # {"latitude": 33.8944, "longitude": -84.4575},  # Chastain Park
        # {"latitude": 33.9601, "longitude": -84.4146},  # Roswell Road
        # {"latitude": 33.7450, "longitude": -84.3733},  # Edgewood
        # {"latitude": 33.9526, "longitude": -84.5499},  # Marietta
        # {"latitude": 34.0103, "longitude": -84.2194},  # Johns Creek
        # {"latitude": 34.0289, "longitude": -84.1986},  # Suwanee
        # {"latitude": 34.0922, "longitude": -84.2726},  # Forsyth County
        # {"latitude": 33.9412, "longitude": -84.2135},  # Peachtree Corners
        # {"latitude": 33.8571, "longitude": -84.0084},  # Snellville
        # {"latitude": 33.7957, "longitude": -84.2311},  # Tucker
        # {"latitude": 33.8822, "longitude": -84.0605},  # Lawrenceville
        # {"latitude": 33.8269, "longitude": -84.3377},  # Druid Hills
        # {"latitude": 33.8048, "longitude": -84.1700},  # Stonecrest
        # {"latitude": 33.7140, "longitude": -84.1520},  # Conyers
        # {"latitude": 33.9123, "longitude": -84.6412},  # Powder Springs
        # {"latitude": 34.0325, "longitude": -83.9927},  # Buford
        # {"latitude": 34.1095, "longitude": -84.0123},  # Flowery Branch
        # {"latitude": 33.7816, "longitude": -84.3954},  # Home Park
        # {"latitude": 33.7501, "longitude": -84.3658},  # Cabbagetown
        # {"latitude": 33.7985, "longitude": -84.3266},  # North Druid Hills
        # {"latitude": 33.9617, "longitude": -84.1294},  # Duluth
        # {"latitude": 34.0861, "longitude": -84.2734},  # Hickory Flat
        {"latitude": 33.8500, "longitude": -84.4650},
        {"latitude": 33.8555, "longitude": -84.4705},
        {"latitude": 33.8610, "longitude": -84.4750},
        {"latitude": 33.8665, "longitude": -84.4805},
        {"latitude": 33.8720, "longitude": -84.4850},
        {"latitude": 33.8775, "longitude": -84.4905},
        {"latitude": 33.8830, "longitude": -84.4950},
        {"latitude": 33.8885, "longitude": -84.5005},
        {"latitude": 33.8940, "longitude": -84.5050},
        {"latitude": 33.8995, "longitude": -84.5105},
        {"latitude": 33.9050, "longitude": -84.5150},
        {"latitude": 33.9105, "longitude": -84.5205},
        {"latitude": 33.9160, "longitude": -84.5250},
        {"latitude": 33.9215, "longitude": -84.5305},
        {"latitude": 33.9270, "longitude": -84.5350},
        {"latitude": 33.9325, "longitude": -84.5405},
        {"latitude": 33.9380, "longitude": -84.5450},
        {"latitude": 33.9435, "longitude": -84.5505},
        {"latitude": 33.9490, "longitude": -84.5550},
        {"latitude": 33.9545, "longitude": -84.5605},
        {"latitude": 33.9600, "longitude": -84.5650},
        {"latitude": 33.9655, "longitude": -84.5705},
        {"latitude": 33.9710, "longitude": -84.5750},
        {"latitude": 33.9765, "longitude": -84.5805},
        {"latitude": 33.9820, "longitude": -84.5850},
        {"latitude": 33.9875, "longitude": -84.5905},
        {"latitude": 33.9930, "longitude": -84.5950},
        {"latitude": 33.9985, "longitude": -84.6005},
        {"latitude": 34.0040, "longitude": -84.6050},
        {"latitude": 34.0095, "longitude": -84.6105},
        {"latitude": 34.0150, "longitude": -84.6150},
        {"latitude": 34.0205, "longitude": -84.6205},
        {"latitude": 34.0260, "longitude": -84.6250},
        {"latitude": 34.0315, "longitude": -84.6305},
        {"latitude": 34.0370, "longitude": -84.6350},
        {"latitude": 34.0425, "longitude": -84.6405},
        {"latitude": 34.0480, "longitude": -84.6450},
        {"latitude": 34.0535, "longitude": -84.6505},
        {"latitude": 34.0590, "longitude": -84.6550},
        {"latitude": 34.0645, "longitude": -84.6605},

    ]

    properties = Property.objects.filter(latitude__isnull=True, longitude__isnull=True)

    for property, location in zip(properties, data) :
        property.latitude = location['latitude']
        property.longitude = location['longitude']
        property.save()
        

def insert_employee_locations() :
    data = [
    {"latitude": 33.7490, "longitude": -84.3880},  # Downtown Atlanta
    {"latitude": 33.7550, "longitude": -84.3900},  
    {"latitude": 33.7620, "longitude": -84.3950},  
    {"latitude": 33.7675, "longitude": -84.4005},  
    {"latitude": 33.7740, "longitude": -84.4050},  
    {"latitude": 33.7805, "longitude": -84.4100},  
    {"latitude": 33.7870, "longitude": -84.4155},  
    {"latitude": 33.7935, "longitude": -84.4200},  
    {"latitude": 33.8000, "longitude": -84.4255},  
    {"latitude": 33.8065, "longitude": -84.4300},  
    {"latitude": 33.8130, "longitude": -84.4355},  
    {"latitude": 33.8195, "longitude": -84.4400},  
    {"latitude": 33.8260, "longitude": -84.4455},  
    {"latitude": 33.8325, "longitude": -84.4500},  
    {"latitude": 33.8390, "longitude": -84.4555},  
    {"latitude": 33.8455, "longitude": -84.4600},  
    ]

    employees = Employee.objects.all()

    for employee, location in zip(employees, data) :
        employee.latitude = location['latitude']
        employee.longitude = location['longitude']
        employee.save()


def insert_properties() :
    data = [
    {"name": "Woodlands Condominium Association, Inc.", "latitude": "34.0535", "longitude": "-84.6505", "address": ""},
    {"name": "CHARLESTON SQUARE CONDO", "latitude": "34.048", "longitude": "-84.645", "address": ""},
    {"name": "VILLAS CONDO ASSN", "latitude": "34.0425", "longitude": "-84.6405", "address": ""},
    {"name": "Summit Unit OA", "latitude": "34.037", "longitude": "-84.635", "address": ""},
    {"name": "Old Norcross Regency Condo", "latitude": "34.0315", "longitude": "-84.6305", "address": ""},
    {"name": "STONEBROOKE COMMONS HOA", "latitude": "34.026", "longitude": "-84.625", "address": ""},
    {"name": "GATES AT JOHNS CREEK POA", "latitude": "34.0205", "longitude": "-84.6205", "address": ""},
    {"name": "CRABAPPLE COMMONS", "latitude": "34.015", "longitude": "-84.615", "address": ""},
    {"name": "OLD SUWANNEE CROSSING", "latitude": "34.0095", "longitude": "-84.6105", "address": ""},
    {"name": "Abberley Towneship Homeowners Association, Inc.", "latitude": "34.004", "longitude": "-84.605", "address": ""},
    {"name": "Deerings Lake", "latitude": "33.9985", "longitude": "-84.6005", "address": ""},
    {"name": "MEDLOCK CORNERS", "latitude": "33.993", "longitude": "-84.595", "address": ""},
    {"name": "HARRIS ORCHARDS", "latitude": "33.9875", "longitude": "-84.5905", "address": ""},
    {"name": "MCCLURE PLACE HOA", "latitude": "33.982", "longitude": "-84.585", "address": ""},
    {"name": "WOODEHAVEN AT CHATTAHOOCHEE CROSSING PROPERTY OWNER'S ASSOCIATION, INC.", "latitude": "33.9765", "longitude": "-84.5805", "address": ""},
    {"name": "DOVER PLACE CONDOS", "latitude": "33.971", "longitude": "-84.575", "address": ""},
    {"name": "ASIAN SQUARE CONDO", "latitude": "33.9655", "longitude": "-84.5705", "address": ""},
    {"name": "BRIDLETON HOA", "latitude": "33.96", "longitude": "-84.565", "address": ""},
    {"name": "ARBORS AT SUWANEE TERRACE CA", "latitude": "33.9545", "longitude": "-84.5605", "address": ""},
    {"name": "DEERINGS CA", "latitude": "33.949", "longitude": "-84.555", "address": ""},
    {"name": "BELLEWOOD CONDO", "latitude": "33.9435", "longitude": "-84.5505", "address": ""},
    {"name": "JOHNS CREEK WALK HOA", "latitude": "33.938", "longitude": "-84.545", "address": ""},
    {"name": "JOHNS CREEK WALK OA", "latitude": "33.9325", "longitude": "-84.5405", "address": ""},
    {"name": "215 ARIZONA TOWNHOME ASSOCIATION", "latitude": "33.927", "longitude": "-84.535", "address": ""},
    {"name": "AMMERSEE LAKE", "latitude": "33.9215", "longitude": "-84.5305", "address": ""},
    {"name": "CORPORATE COMMONS", "latitude": "33.916", "longitude": "-84.525", "address": ""},
    {"name": "ARDSLEY PARK", "latitude": "33.9105", "longitude": "-84.5205", "address": ""},
    {"name": "PEACHTREE COURT HOA", "latitude": "33.905", "longitude": "-84.515", "address": ""},
    {"name": "HOLBROOK FARM HOA", "latitude": "33.8995", "longitude": "-84.5105", "address": ""},
    {"name": "VILLAS AT RIVER PARK HOA", "latitude": "33.894", "longitude": "-84.505", "address": ""},
    {"name": "OVERTURE AT ENCORE NEIGHBORHOOD ASSN", "latitude": "33.8885", "longitude": "-84.5005", "address": ""},
    {"name": "SADDLEBROOK GLEN CA", "latitude": "33.883", "longitude": "-84.495", "address": ""},
    {"name": "GREATWOOD GLEN HOA", "latitude": "33.8775", "longitude": "-84.4905", "address": ""},
    {"name": "ASHEBROOKE HOA", "latitude": "33.872", "longitude": "-84.485", "address": ""},
    {"name": "THORNHILL HOA", "latitude": "33.8665", "longitude": "-84.4805", "address": ""},
    {"name": "RETREAT AT STERLING ON THE LAKE", "latitude": "33.861", "longitude": "-84.475", "address": ""},
    {"name": "Timberidge on Lanier Condominium Association, Inc.", "latitude": "33.8555", "longitude": "-84.4705", "address": ""},
    {"name": "Settlers' Lake Homeowners' Association, Inc", "latitude": "33.85", "longitude": "-84.465", "address": ""},
    {"name": "Deerfield Township Homeowners Association, Inc.", "latitude": "34.0861", "longitude": "-84.2734", "address": ""},
    {"name": "VILLAGE AT IVY CREEK CA", "latitude": "33.9617", "longitude": "-84.1294", "address": ""},
    {"name": "WHISPERING WOODS CA", "latitude": "33.7985", "longitude": "-84.3266", "address": ""},
    {"name": "WYNDHAM PARK CA", "latitude": "33.7501", "longitude": "-84.3658", "address": ""},
    {"name": "HERITAGE POINTE HOA", "latitude": "33.7816", "longitude": "-84.3954", "address": ""},
    {"name": "RIVER FALLS CA", "latitude": "34.1095", "longitude": "-84.0123", "address": ""},
    {"name": "HERITAGE POINT POA", "latitude": "34.0325", "longitude": "-83.9927", "address": ""},
    {"name": "Brookhaven at Sugarloaf Condominium Association, Inc.", "latitude": "33.9123", "longitude": "-84.6412", "address": ""},
    {"name": "The Heritage at Grayson Homeowners Association, Inc.", "latitude": "33.714", "longitude": "-84.152", "address": ""},
    {"name": "Trent Village OA", "latitude": "33.8048", "longitude": "-84.17", "address": ""},
    {"name": "ARBORS @ SUGARLOAF", "latitude": "33.8269", "longitude": "-84.3377", "address": ""},
    {"name": "BRENTWOOD ESTATES HOA", "latitude": "33.8822", "longitude": "-84.0605", "address": ""},
    {"name": "IDLEWOOD PARC CA", "latitude": "33.7957", "longitude": "-84.2311", "address": ""},
    {"name": "RETREAT AT BAY CREEK CA", "latitude": "33.8571", "longitude": "-84.0084", "address": ""},
    {"name": "HAMILTON PRESERVE HOA", "latitude": "33.9412", "longitude": "-84.2135", "address": ""},
    {"name": "LA VISTA CONDO ASSN", "latitude": "34.0922", "longitude": "-84.2726", "address": ""},
    {"name": "Charleston Bay", "latitude": "34.0289", "longitude": "-84.1986", "address": ""},
    {"name": "Leeward Walk Swim and Tennis Club Inc", "latitude": "34.0103", "longitude": "-84.2194", "address": ""},
    {"name": "Avocet POA", "latitude": "33.9526", "longitude": "-84.5499", "address": ""},
    {"name": "COUNTRY HILLS ESTATES", "latitude": "33.745", "longitude": "-84.3733", "address": ""},
    {"name": "Norgate Manor Condos", "latitude": "33.9601", "longitude": "-84.4146", "address": ""},
    {"name": "Huntcliff Mews HOA", "latitude": "33.8944", "longitude": "-84.4575", "address": ""},
    {"name": "Executive Park Condos", "latitude": "33.6466", "longitude": "-84.4497", "address": ""},
    {"name": "Dunwoody Square TH Condo", "latitude": "34.8824", "longitude": "-85.5245", "address": ""},
    {"name": "Deerings Meadows", "latitude": "34.9524", "longitude": "-85.259", "address": ""},
    {"name": "Peachtree Place HOA", "latitude": "34.7722", "longitude": "-84.969", "address": ""},
    {"name": "Dillards Crossing", "latitude": "34.7303", "longitude": "-84.4838", "address": ""},
    {"name": "WATER STONE CROSSING COMMUNITY ASSOCIATION", "latitude": "34.6259", "longitude": "-84.1907", "address": ""},
    {"name": "RICHMOND ROW THA", "latitude": "34.4984", "longitude": "-83.9857", "address": ""},
    {"name": "HANOVER MIDTOWN MASTER CONDO ASSN", "latitude": "34.3306", "longitude": "-83.8403", "address": ""},
    {"name": "LIBERTY HAMPSHIRE PLACE HOA", "latitude": "34.2315", "longitude": "-84.1582", "address": ""},
    {"name": "Sweetwater Commons TH", "latitude": "34.1083", "longitude": "-84.0377", "address": ""},
    {"name": "Pittard Hill Point", "latitude": "34.0866", "longitude": "-84.2941", "address": ""},
    {"name": "Peachtree Forest", "latitude": "33.96", "longitude": "-83.3779", "address": ""},
    {"name": "Brickton Station Homeowners Association, Inc.", "latitude": "34.0179", "longitude": "-84.3736", "address": ""},
    {"name": "Chatham Village HOA", "latitude": "33.9786", "longitude": "-84.4394", "address": ""},
    {"name": "WINDGATE HOA", "latitude": "33.8643", "longitude": "-84.6003", "address": ""},
    {"name": "North Forke Plantation HOA", "latitude": "33.769", "longitude": "-84.5666", "address": ""},
    {"name": "WESTBURY PARK COMMUNITY HOA", "latitude": "33.6897", "longitude": "-84.4413", "address": ""},
    {"name": "Riveredge Landing", "latitude": "33.6942", "longitude": "-84.5304", "address": ""},
    {"name": "DEL MAR CLUB AT HARBINS HOA", "latitude": "33.7243", "longitude": "-84.3811", "address": ""},
    {"name": "TRINITY PARK HOA", "latitude": "33.7393", "longitude": "-84.3187", "address": ""},
    {"name": "St Johns Park HOA", "latitude": "33.7537", "longitude": "-84.3121", "address": ""},
    {"name": "BRECKINRIDGE STATION CA", "latitude": "33.7732", "longitude": "-84.365", "address": ""},
    {"name": "Miller's Pointe Homeowners Association, Inc.", "latitude": "33.8804", "longitude": "-84.4683", "address": ""},
    {"name": "Deerhaven Phase 3 Homeowners Association, Inc.", "latitude": "33.8763", "longitude": "-84.4565", "address": ""},
    {"name": "Town Square on Glenn Abby Master Association, Inc.", "latitude": "33.7842", "longitude": "-84.4074", "address": ""},
    {"name": "Arlo Modern Townhome Association, Inc.", "latitude": "33.7578", "longitude": "-84.4111", "address": ""},
    {"name": "The Owners Association Of Hawk’s Landing, Inc.", "latitude": "33.8444", "longitude": "-84.4741", "address": ""},
    {"name": "Towns at Glenn Abby Homeowners Association, Inc.", "latitude": "33.7006", "longitude": "-84.3511", "address": ""},
    {"name": "Overlook at Hilltop Homeowners Association, Inc.", "latitude": "33.7475", "longitude": "-84.4337", "address": ""},
    {"name": "DEERHAVEN COMMUNITY ASSOCIATION, INC.", "latitude": "33.7748", "longitude": "-84.2963", "address": ""},
    {"name": "Promenade Ridge Homeowners Association, Inc.", "latitude": "33.9391", "longitude": "-84.519", "address": ""},
    {"name": "HERITAGE POINT NA", "latitude": "33.9174", "longitude": "-84.3796", "address": ""},
    {"name": "JOHNS CREEK WALK HOA", "latitude": "33.8691", "longitude": "-84.3356", "address": ""},
    {"name": "JOHNS CREEK WALK OA", "latitude": "33.7153", "longitude": "-84.2531", "address": ""},
    {"name": "Chatham Village HOA", "latitude": "33.7644", "longitude": "-84.3952", "address": ""},
    {"name": "Dillards Crossing", "latitude": "33.7586", "longitude": "-84.3733", "address": ""} 
    ]

    for property in data :
        property_obj = Property.objects.create(name=property['name'], nick_name=property['name'], latitude=float(property['latitude']), longitude=float(property['longitude']))
        property_obj.location = Point(property_obj.longitude, property_obj.latitude)
        property_obj.save()


def insert_property_fee() :
    data = [
    325, 931, 2040.17, 2572.28, 995, 2343.25, 4116.67, 2975.67, 2322.33, 1201, 
    691.67, 1146.9, 1056.75, 1234.58, 2330, 1186.5, 728.08, 2050.33, 1041.67, 2028, 
    3383.58, 2337.25, 1792.92, 1715.67, 1178.5, 1879.67, 995, 495, 495, 1890, 
    1125, 590.17, 1598.75, 995, 875, 1333.33, 973.33, 1003.25, 1658.33, 1477.88, 
    1189.33, 1395, 1795, 2350, 1210.58, 918.75, 927, 1956.08, 1092, 1058.84, 
    2500, 1450, 495, 3031.42, 1095.17, 2717.5, 1020, 1291.66, 1129.46, 1419, 
    1300, 1500, 495, 2032, 900, 1152.57, 1139.5, 1085, 1350.63, 2494.83, 1980.59, 
    2624, 1102, 1050, 945, 950, 1789.11, 2245, 995, 1325, 2275, 526, 1128, 
    1694.35, 1055, 971, 3816.67, 825, 800, 995, 495, 676, 1090, 495, 1650, 995, 
    2500, 995
    ]

    count = 1
    for fee in data :
        property = Property.objects.filter(id=count).first()
        PropertyManagementFee.objects.create(property=property, monthly_fee=fee)
        count += 1


def insert_property_assignment() :
    data = [
    {"property": 85, "manager": 12, "start_date": "2024-09-30", "end_date": None},
    {"property": 67, "manager": 11, "start_date": "2024-09-30", "end_date": None},
    {"property": 31, "manager": 6, "start_date": "2024-09-30", "end_date": None},
    {"property": 26, "manager": 8, "start_date": "2024-09-30", "end_date": None},
    {"property": 20, "manager": 7, "start_date": "2024-09-30", "end_date": None},
    {"property": 10, "manager": 7, "start_date": "2024-09-30", "end_date": None},
    {"property": 6, "manager": 5, "start_date": "2024-09-30", "end_date": None},
    {"property": 99, "manager": 4, "start_date": "2024-09-30", "end_date": None},
    {"property": 101, "manager": 12, "start_date": "2024-08-01", "end_date": "2024-12-31"},
    {"property": 100, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 99, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 98, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 97, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 96, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 95, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 94, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 93, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 92, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 91, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 90, "manager": 12, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 89, "manager": 11, "start_date": "2024-08-01", "end_date": "2024-12-31"},
    {"property": 88, "manager": 11, "start_date": "2024-08-01", "end_date": "2024-12-31"},
    {"property": 87, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 86, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 85, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 84, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 83, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 82, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 81, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 80, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 79, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 78, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 77, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 76, "manager": 11, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 75, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 74, "manager": 10, "start_date": "2024-09-01", "end_date": "2024-12-31"},
    {"property": 73, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 72, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 71, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 70, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 69, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 68, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 67, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 66, "manager": 10, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 60, "manager": 9, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 64, "manager": 9, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 63, "manager": 9, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 62, "manager": 9, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 59, "manager": 9, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 58, "manager": 9, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 57, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 56, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 55, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 54, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 53, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 52, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 51, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 50, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 49, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 48, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 47, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 46, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 45, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 44, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 43, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 42, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 41, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 40, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 39, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 38, "manager": 8, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 37, "manager": 7, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 36, "manager": 6, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 35, "manager": 6, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 34, "manager": 6, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 33, "manager": 5, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 32, "manager": 5, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 31, "manager": 5, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 30, "manager": 5, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 29, "manager": 5, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 28, "manager": 5, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 27, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 26, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 25, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 24, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 23, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 22, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 21, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 20, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 19, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 18, "manager": 4, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 17, "manager": 3, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 16, "manager": 3, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 15, "manager": 3, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 14, "manager": 3, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 13, "manager": 3, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 12, "manager": 3, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 11, "manager": 2, "start_date": "2024-07-01", "end_date": "2024-12-31"},
    {"property": 10, "manager": 2, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 9, "manager": 2, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 8, "manager": 2, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 7, "manager": 2, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 6, "manager": 2, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 5, "manager": 1, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 4, "manager": 1, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 3, "manager": 1, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 2, "manager": 1, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    {"property": 1, "manager": 1, "start_date": "2024-07-01", "end_date": "2024-09-30"},
    ]
    
    for record in data :
        division_manager = Employee.objects.filter(id=12).first()
        regional_director = Employee.objects.filter(id=11).first()
        property_manager = Employee.objects.filter(id=record['manager']).first()
        property = Property.objects.filter(id=record['property']).first()
        PropertyAssignment.objects.create(property=property, property_manager=property_manager, division_manager=division_manager, regional_director=regional_director, start_date=record['start_date'], end_date=record['end_date'])


def add_employee_location() :
    employee_obj = Employee.objects.all()
    for employee in employee_obj :
        employee.location = Point(employee.longitude, employee.latitude)
        employee.save()

def add_properties_location() :
    properties = Property.objects.all()
    for property in properties :
        property.location = Point(property.longitude, property.latitude)
        property.save()


def add_salary_multiplier() :
    PropertyAssignment.objects.filter(end_date="2024-12-31").update(end_date=None)
    PropertyAssignment.objects.filter(end_date__isnull=False).update(active=False)

    Employee.objects.filter(job_title=keys.PROPERTY_MANAGER).update(salary=50000)
    Employee.objects.filter(job_title=keys.DIVISION_MANAGERS).update(salary=100000)
    Employee.objects.filter(job_title=keys.REGIONAL_DIRECTOR).update(salary=150000)

    employees = Employee.objects.filter(job_title=keys.PROPERTY_MANAGER)
    for employee in employees :
        monthly_management_fee = PropertyAssignment.objects.filter(property_manager=employee, active=True).annotate(monthly_fee=Coalesce(F('property___management_fee__monthly_fee'), Value(0), output_field=DecimalField(max_digits=10, decimal_places=2))).aggregate(total_fee=Sum('monthly_fee'))['total_fee'] or 0
        annual_management_fee = float(monthly_management_fee * 12)
        
        salary = employee.salary

        salary_multiplier = annual_management_fee/salary
        salary_multiplier = round(salary_multiplier, 2)

        employee.salary_multiplier = salary_multiplier

        if not employee.location :
            employee.latitude = 33.774
            employee.longitude = -84.405
            employee.location = Point(employee.longitude, employee.latitude)

        employee.save()


def remove_space() :
    for employee in Employee.objects.all():
        employee.full_name = employee.full_name.rstrip()
        employee.save()  

    duplicate_names = Employee.objects.values('full_name').annotate(name_count=Count('id')).filter(name_count__gt=1)

# Fetch employees with duplicate names
    employees_with_duplicates = Employee.objects.filter(full_name__in=[entry['full_name'] for entry in duplicate_names])

    # Print results
    for emp in employees_with_duplicates:
        print(emp.id, emp.full_name)    


def new_function() :
    list = ['Ashley Nohrenberg', 'Bodie Brown', 'Dennis Hoffman', 'Elysia Bonner', 'Eric Behning', 
    'Julie Johnson', 'Marc Lewchuck', 'Michele Richards', 'Nia Terry-Childs', 
    'Sarah Smith', 'Stephanie Panagiotides', 'Tracy Lanard', ]

    for employee in list :
        division_manager = Employee.objects.filter(full_name=employee, job_title=keys.DIVISION_MANAGERS).first()

        property_manager = Employee.objects.filter(full_name=employee, job_title=keys.PROPERTY_MANAGER).first()

        if property_manager :
            PropertyAssignment.objects.filter(property_manager=property_manager).update(property_manager=division_manager)
            property_manager.delete()

    list = ['Will Stanley', 'Robyn Hicks', ]    

    for employee in list :
        regional_manager = Employee.objects.filter(full_name=employee, job_title=keys.REGIONAL_DIRECTOR).first()

        division_manager = Employee.objects.filter(full_name=employee, job_title=keys.DIVISION_MANAGERS).first()
        if division_manager :
            PropertyAssignment.objects.filter(division_manager=division_manager).update(division_manager=regional_manager)
            division_manager.delete()

        property_manager = Employee.objects.filter(full_name=employee, job_title=keys.PROPERTY_MANAGER).first()
        if property_manager :
            PropertyAssignment.objects.filter(property_manager=property_manager).update(property_manager=regional_manager)
            property_manager.delete()

from helper.functions import get_quarter_dates
def check() :
    # data = PropertyAssignment.objects.filter(property__name="Ashford Park Condominium Association, Inc", property_manager__full_name="Eric Jerral")
    # print(data)
    
    start_period, end_period = get_quarter_dates(2024, 4)

    properties = PropertyAssignment.objects.filter(division_manager=6, start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True)).values('property').distinct()

    
    data = PropertyAssignment.objects.filter(property__in=properties, property_manager__full_name="Jonathan Groff", start_date__lte=end_period).filter(Q(division_manager=6) | Q(division_manager=None)).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True))
    list = []
    list2=[]
    for record in data :
        if record.property.name not in list :
            list.append(record.property.name)
            # list.append(record.id)
    print(list)    
    print(list2)    


def check_lost() :
    data = [
    "Sweetgrass Estates OA",
    "Highlands Park Owners Assn",
    "Gates at Bouldercrest UOA",
    "Brighton Master Assn",
    "Caroleton Assn",
    "Caroleton Townhomes Assn",
    "Crawford Creek CA",
    "Emerson At Crawford Creek",
    "Sinclair HOA",
    "Bishops Gate Townhome Assn",
    "Preserve at Nesbit Ferry",
    "Magnolias NA",
    "Woodlands at Saraland POA",
    "Steeplechase Condo",
    "Blueberry Hill HOA",
    "Woodlawn Phase 2 -  3 POA",
    "Bent Pines",
    "Swift Creek COA",
    "Firethorne OA",
    "Woodlands At Saraland Ph 3 OA",
    "Osprey Ridge COA",
    "Magnolia Trace",
    "Gaineswood POA",
    "Orchid Isles East Townhomes HOA",
    "Glenleigh HOA",
    "Waterside Resort OA",
    "Links at Canebrake OA",
    "Bridlewood Farms HOA",
    "Rosefield OA",
    "Annelise Park CA",
    "Ridgecreek Condo",
    "Heritage Square UOA",
    "Fox Creek HOA",
    "Kennebec OA",
    "Greenwood Industrial Park OA",
    "Rileywood POA",
    "Jessica Creek POA",
    "Kingwood Garden",
    "Lenox Pointe OA",
    "Savannah Village HOA",
    "Dunwoody Springs CA",
    "Towns at the Junction CA",
    "Wintergreen Condo",
    "Wetherbrooke NA",
    "North Lake HOA",
    "Gardens Condo",
    "Marion Place HOA",
    "Montego Manor",
    "Blackstone Lakes OA",
    "Carlyle Woods Condos",
    "Historic Malbis POA",
    "Gulf Winds East OA",
    "Heritage at Roswell NA",
    "Collier Place HOA",
    "Autumn Lake HOA",
    "Greer Park HOA",
    "Westoak Community Assn",
    "Walden Pond Coweta County HOA",
    "3660 Peachtree Road Condos",
    "Creekstone Village HOA",
    "Walk at Heritage at Roswell Condo",
    "River Crest NA",
    "Paradise Retreat at Miramar Beach",
    "Avian Forest HOA",
    "Champions View CA",
    "Chateau Royale HOA",
    "Evian Condo Assn",
    "Cottages of Roswell OA",
    "Portland Row CA",
    "Augusta Court",
    "Beau Chene Estates POA",
    "Hedges Park HOA",
    "Woodmont Golf And Country Club CA",
    "Prescott Ridge Condo",
    "Plantation Condo",
    "Atlanta Georgetown Condo",
    "Doss Ferry HOA",
    "McCalla Trace OA",
    "Winslow Parc",
    "505 On Fifth Master Assn",
    "505 on Fifth Residential Condo",
    "Sierra & Burlington Estates OA",
    "Heritage Green HOA",
    "Brownstones at Habersham HOA",
    "Rock Creek POA",
    "Royal Cove",
    "Paces Green Community Assn",
    "Stillwater POA",
    "Chaparral OA",
    "Fox Run POA",
    "Bristol Square HOA",
    "Fairways II",
    "Bridle Creek CA",
    "Poplar Preserve HOA",
    "Chattahoochee Run CA",
    "100 Bancroft COA",
    "Palms Condo Assn",
    "Tropic Schooner",
    "Townsend Place OA",
    "Tops'l Beach Manor",
    "Middleton HOA",
    "Orchid Isles HOA",
    "Retreat at Bon Secour OA",
    "Villages of Pike Road HOA",
    "Lakeside at River Green HOA",
    "Retreat at River Green THA",
    "Preserve at Dove Creek HOA",
    "Roberts Cove HOA",
    "Weatherstone Park HOA",
    "Maynard Terrace TH",
    "Willow Pointe Owners Assn",
    "Sea Pines 1",
    "Beckham Place at Morningside CA",
    "New Talley Station CA",
    "Flats At New Talley Station Condo",
    "Flats at Eloise Condo",
    "Eloise at Grant Park CA",
    "Park 108 Condo Assn",
    "Summer Lake POA",
    "Cottages at Point Clear COA",
    "Crystal Dunes OA",
    "Blakeley Forest HOA",
    "Water Oak Estates CA",
    "Braselton Village CA",
    "Cottages of Portico COA",
    "Tropical Isle COA",
    "Fairfield Pointe Village OA",
    "Charmont Estates HOA",
    "Liberty Lofts and Townhomes",
    "Danbury Parc HOA",
    "Rhodes Farm POA",
    "Oldetowne Condo",
    "Bella Vita Condo OA",
    "Vista Gardens",
    "Saddlebrook CA",
    "Theatre District Lofts Owners Assoc",
    "Cobblestone Creek CA",
    "Sides Moreno Point West OA",
    "The St Charles Condo",
    "Orchards of Big Creek",
    "Dresden Square HOA",
    "Breakers East OA",
    "Gayfer Court COA",
    "Heritage at Vinings NA",
    "Hampton Ridge HOA",
    "Commerce Row OA",
    "Cloister OA",
    "Berkley Hills NA",
    "Castle Pointe Hillside Commons HOA",
    "Addies Place HOA",
    "Browns Mill Village Master CA",
    "Eastwood Village",
    "Abbotts View HOA",
    "Carson Oaks HOA",
    "Jade East Towers OA",
    "Apple Pie Ridge HOA",
    "Graydon Buckhead Condo",
    "Vickery Lake HOA",
    "Centennial Commons HOA",
    "Enclave at Park Ridge HOA",
    "Riverbrooke HOA",
    "Churchill POA",
    "Creek Park OA",
    "Unison Townhomes Condo Assn",
    "Brighton Landing HOA",
    "Cove Condominium",
    "Dunwoody-Woodlands Condo Assn",
    "Greenwood Lofts Condo Assn",
    "Marbella Condo",
    "Marbella Master Assoc",
    "Kingston Gate HOA",
    "Winship Farms HOA",
    "Calusa Bay HOA",
    "Wieuca Overlook HOA",
    "Tuscan Ridge HOA",
    "Lafrance Street Lofts Condo",
    "Kokomo Kove OA",
    "Walton Plantation Master"
]

    # list = []
    # for name in data :
    #     if not PropertyAssignment.objects.filter(property__nick_name__icontains=name).exists() :
    #         list.append(name)
    # print(list)        
    
    list = []
    for name in data :
        property = Property.objects.filter(nick_name__icontains=name).first() 
        if property :
            print(property.name, property.id)   
        else :
            list.append(name)  

    print(list)               


def check_dm() :
    start_date, end_date = get_quarter_dates(2025, 1)

  
    queryset = PropertyAssignment.objects.filter(regional_director__full_name="Will Stanley", division_manager__full_name="Stephanie Panagiotides", start_date__lte=end_date).filter(Q(end_date__gte=start_date) | Q(end_date__isnull=True))
    
    list = []
    for data in queryset :
        list.append(data.id)

    print(list)

    
    queryset = PropertyAssignment.objects.filter(regional_director__full_name="Robyn Hicks", division_manager__full_name="Dawn Hardiman", start_date__lte=end_date).filter(Q(end_date__gte=start_date) | Q(end_date__isnull=True))

    list2 = []
    for data in queryset :
        list2.append(data.id)

    print(list2)


def get_dm_list() :
    employees = Employee.objects.filter(job_title=keys.DIVISION_MANAGERS)
    for employee in employees :
        data = {'name' : employee.full_name, 'id' : employee.id}
        print(data)


def property_managed_data() :
    data = [
        {
            "month": 1,
            "year": 2023,
            "new_properties": 7,
            "lost_properties": 16,
            "total_managed": 1111
        },
        {
            "month": 2,
            "year": 2023,
            "new_properties": 8,
            "lost_properties": 13,
            "total_managed": 1106
        },
        {
            "month": 3,
            "year": 2023,
            "new_properties": 10,
            "lost_properties": 19,
            "total_managed": 1097
        },
        {
            "month": 4,
            "year": 2023,
            "new_properties": 4,
            "lost_properties": 13,
            "total_managed": 1088
        },
        {
            "month": 5,
            "year": 2023,
            "new_properties": 4,
            "lost_properties": 13,
            "total_managed": 1079
        },
        {
            "month": 6,
            "year": 2023,
            "new_properties": 7,
            "lost_properties": 16,
            "total_managed": 1070
        },
        {
            "month": 7,
            "year": 2023,
            "new_properties": 6,
            "lost_properties": 12,
            "total_managed": 1064
        },
        {
            "month": 8,
            "year": 2023,
            "new_properties": 8,
            "lost_properties": 10,
            "total_managed": 1062
        },
        {
            "month": 9,
            "year": 2023,
            "new_properties": 9,
            "lost_properties": 20,
            "total_managed": 1051
        },
        {
            "month": 10,
            "year": 2023,
            "new_properties": 9,
            "lost_properties": 12,
            "total_managed": 1048
        },
        {
            "month": 11,
            "year": 2023,
            "new_properties": 4,
            "lost_properties": 9,
            "total_managed": 1043
        },
        {
            "month": 12,
            "year": 2023,
            "new_properties": 7,
            "lost_properties": 25,
            "total_managed": 1025
        },
        {
            "month": 1,
            "year": 2024,
            "new_properties": 10,
            "lost_properties": 3,
            "total_managed": 1032
        },
        {
            "month": 2,
            "year": 2024,
            "new_properties": 3,
            "lost_properties": 16,
            "total_managed": 1019
        },
        {
            "month": 3,
            "year": 2024,
            "new_properties": 7,
            "lost_properties": 14,
            "total_managed": 1012
        },
        {
            "month": 4,
            "year": 2024,
            "new_properties": 8,
            "lost_properties": 11,
            "total_managed": 1009
        },
        {
            "month": 5,
            "year": 2024,
            "new_properties": 6,
            "lost_properties": 10,
            "total_managed": 1005
        },
        {
            "month": 6,
            "year": 2024,
            "new_properties": 6,
            "lost_properties": 9,
            "total_managed": 1002
        },
        {
            "month": 7,
            "year": 2024,
            "new_properties": 6,
            "lost_properties": 2,
            "total_managed": 1006
        },
        {
            "month": 8,
            "year": 2024,
            "new_properties": 8,
            "lost_properties": 4,
            "total_managed": 1010
        },
        {
            "month": 9,
            "year": 2024,
            "new_properties": 15,
            "lost_properties": 6,
            "total_managed": 1019
        },
        {
            "month": 10,
            "year": 2024,
            "new_properties": 17,
            "lost_properties": 5,
            "total_managed": 1031
        },
        {
            "month": 11,
            "year": 2024,
            "new_properties": 12,
            "lost_properties": 4,
            "total_managed": 1039
        },
        {
            "month": 12,
            "year": 2024,
            "new_properties": 8,
            "lost_properties": 14,
            "total_managed": 1033
        },
        {
            "month": 1,
            "year": 2025,
            "new_properties": 5,
            "lost_properties": 17,
            "total_managed": 1021
        }
    ]

    for record in data :
        PropertyManagedMonthlyReport.objects.create(year=record['year'], month=record['month'], new_properties=record['new_properties'], lost_properties=record['lost_properties'], total_managed=record['total_managed'])



def add_assoc_type_id() :
    data =  [
	{
		"AssocCode" : "Model",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "000",
		"AssocTypeID" : -99
	},
	{
		"AssocCode" : "999",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "396",
		"AssocTypeID" : -6
	},
	{
		"AssocCode" : "RMTest",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1584",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1719",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1759",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1807",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1616",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "877",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1822",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1682",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1980",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "420",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "461",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1886",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1929",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1981",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2140",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2143",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1953",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2244",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2279",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2293",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2294",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2238",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2245",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2229",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2305",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2137",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "571",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "916",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "995",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "996",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1669",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "460",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "233",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1774",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1013",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1148",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "759",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1819",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2154",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2139",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1569",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1643",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1813",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1497",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1468",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1665",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1738",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1748",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1767",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2011",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1599",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1844",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1411",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1605",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "961",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1674",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1993",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1007",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1528",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "855",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "868",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1729",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1470",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2019",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2046",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2047",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1507",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1965",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2057",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1492",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "730",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "982",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1263",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1635",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "554",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "828",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1473",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1913",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1932",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2032",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2141",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1730",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "264",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "498",
		"AssocTypeID" : 2
	},
	{
		"AssocCode" : "806",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "889",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2128",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "274",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1652",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "882",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1285",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1707",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2005",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2006",
		"AssocTypeID" : -4
	},
	{
		"AssocCode" : "2039",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1832",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1765",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2079",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2095",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "447",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2018",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2171",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1912",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1914",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2227",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2240",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2243",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2283",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2311",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2287",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2235",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2242",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2246",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2289",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2290",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2310",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2302",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2231",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2248",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2275",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2276",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2303",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2306",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2277",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1320",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2160",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1471",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2114",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "234",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1794",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "931",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "933",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2173",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2181",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2213",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2191",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2203",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1655",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "536",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1483",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2142",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2135",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1673",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1580",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "673",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "698",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "943",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "310",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1152",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "808",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1442",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1525",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1958",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1459",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1474",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "455",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1026",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "804",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1734",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1526",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "389",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1333",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1530",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1879",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2125",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1610",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1155",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1203",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "353",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1157",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2230",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2228",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1687",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1688",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1689",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1697",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1704",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1716",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1930",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2239",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2286",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2318",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2247",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2268",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2285",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2309",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2260",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2298",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1581",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1234",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1386",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2053",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2054",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2055",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1183",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1449",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "227",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "857",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "435",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "436",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1789",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "488",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1611",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "433",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1649",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "517",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1779",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "568",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1407",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "562",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1398",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1905",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1907",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1908",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1909",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1919",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1934",
		"AssocTypeID" : 2
	},
	{
		"AssocCode" : "1976",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "354",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1656",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1602",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2010",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "924",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1771",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1332",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2094",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "270",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "381",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "494",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "755",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1505",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1094",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2144",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1107",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1160",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "429",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1297",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "324",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1322",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1623",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "445",
		"AssocTypeID" : -4
	},
	{
		"AssocCode" : "1240",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1086",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1176",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1577",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1739",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "365",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "282",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "968",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2110",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "392",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1095",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "778",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1809",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1891",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "364",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "927",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1723",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1826",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "805",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "321",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "988",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1650",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1084",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "711",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1661",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1951",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2045",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "558",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "633",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1869",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1963",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1223",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1850",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1856",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1330",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1346",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1344",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2036",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "450",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "402",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "598",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "991",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1790",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1282",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2003",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "791",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1625",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1969",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2145",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1097",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1186",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1756",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "971",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2000",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2002",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2056",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "766",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1025",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "428",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1803",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2026",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "543",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "987",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2159",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1745",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1352",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1224",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1795",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2066",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2091",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1418",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1287",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1855",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1881",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2224",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1764",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1782",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2007",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2037",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2096",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2097",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2103",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2030",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1705",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1717",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1927",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2022",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1964",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2008",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2009",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1988",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2033",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1246",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1372",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1892",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1986",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1884",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1750",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1853",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1357",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1675",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1821",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1399",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2158",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2208",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2216",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1364",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1979",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1984",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1754",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1758",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2119",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1982",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1145",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1570",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2205",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2127",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1249",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2255",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2257",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2297",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2250",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2261",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2288",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2300",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2301",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1375",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "859",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "947",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "871",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "272",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1731",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "731",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "695",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2004",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1376",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "288",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "566",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "588",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2206",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "244",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1336",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1093",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "812",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1397",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1839",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1402",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "219",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1773",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1644",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1058",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1852",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1629",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1608",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1975",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2083",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1478",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1620",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1413",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1233",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "775",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1947",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "569",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "680",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2112",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2210",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1212",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1985",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1174",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1443",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "245",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "246",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "247",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "291",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1751",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1510",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1553",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1141",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1820",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "318",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2133",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2157",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1889",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1574",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1949",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "334",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1273",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2052",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1197",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1780",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2104",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2146",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2167",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1933",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1978",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2051",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2062",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2071",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "928",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1571",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1757",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1775",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "423",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "412",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "717",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2077",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1430",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1520",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2060",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2234",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2249",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2259",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2273",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2274",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2258",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2262",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2280",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2296",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1991",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2013",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1928",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1052",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1816",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "453",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2148",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "393",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1463",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1922",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1923",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1903",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1910",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1917",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1925",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2093",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1838",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2034",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "728",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1870",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1090",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1878",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1741",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "214",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1762",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "576",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "597",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "840",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1085",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "465",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "727",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2041",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1427",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1638",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "723",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1960",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1511",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1721",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1067",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1940",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "565",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "592",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "513",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "232",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "560",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1865",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1564",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1503",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1939",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "277",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "384",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "209",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1797",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "846",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1872",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1331",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1867",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1672",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2100",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "864",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2123",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "366",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1453",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1172",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "627",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2081",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1144",
		"AssocTypeID" : -4
	},
	{
		"AssocCode" : "1805",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "789",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1512",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1562",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2219",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2172",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2175",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2177",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2178",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2179",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2180",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2183",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2184",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2185",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2186",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2187",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2188",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2189",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2190",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2220",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2192",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2194",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2195",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2196",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2197",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2198",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2199",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2200",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2202",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2204",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1971",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "585",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "638",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "503",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "380",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "582",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "333",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "538",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1859",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2061",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "518",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "813",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1261",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1676",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2151",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1139",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1140",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1200",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1220",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1327",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1448",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1592",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1606",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1772",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1405",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "451",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2161",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1158",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2017",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2082",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1818",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2038",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "884",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1888",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2223",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1022",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1312",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1776",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2086",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "850",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1808",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2236",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2278",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2304",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2266",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2284",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "507",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1573",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "564",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "383",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "346",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1746",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1786",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1388",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1554",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1647",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1640",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1543",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1545",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1536",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1537",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1551",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1556",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "347",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "570",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "839",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2015",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "734",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1132",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2120",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "210",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2044",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1472",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1458",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "777",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1377",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1513",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1678",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "408",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "852",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "814",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "883",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1417",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "413",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "986",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1169",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2150",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2040",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "235",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2164",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1108",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1600",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2106",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1256",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1542",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "265",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1334",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1873",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "526",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1390",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "699",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1080",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1143",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1088",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1338",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "207",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1591",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1378",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1211",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1317",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1277",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2088",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1858",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2162",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1681",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2031",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2085",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1996",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "531",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1868",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1806",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1657",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1977",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "965",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2124",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1555",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1834",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2136",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1882",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1804",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2168",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2207",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1785",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1944",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1006",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1793",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1896",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1897",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1901",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1902",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1915",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1920",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1444",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "826",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "751",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "769",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2166",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "256",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "957",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1893",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "242",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "276",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1828",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2155",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1447",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1595",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1864",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1362",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1586",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1622",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1367",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1419",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1642",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1217",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1219",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1226",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1970",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "670",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "869",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1550",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "958",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "932",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "369",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1737",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1019",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1064",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2073",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2098",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2099",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2108",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2116",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2122",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2049",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2232",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2267",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2307",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1441",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1035",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "967",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1151",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1041",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1135",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "472",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "285",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1173",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1810",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1347",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1373",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1329",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "833",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1078",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2024",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1973",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1279",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1961",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "992",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "228",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "253",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2111",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1428",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1895",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1898",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1906",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1924",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2065",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1050",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2316",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1296",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1408",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1409",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1770",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2042",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "782",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1752",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1482",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2063",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2126",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2212",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2101",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1637",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "229",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1541",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1561",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1768",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1123",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1436",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1824",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "471",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "485",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1658",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1514",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1621",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1617",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1761",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1177",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1646",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1885",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2251",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2256",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2272",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2295",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2233",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2237",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2241",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2254",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2269",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2299",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1597",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2147",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2149",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1863",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "281",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2078",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2090",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1021",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1959",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1563",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1791",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1572",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1578",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1579",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2138",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1829",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "851",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2105",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "286",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2215",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1005",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2118",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2087",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1324",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2076",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1450",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "468",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1209",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1777",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1833",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2084",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2107",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1214",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1694",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1698",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1700",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2152",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1983",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2020",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1989",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2074",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1071",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2089",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "985",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "719",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1529",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1002",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "367",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1722",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "970",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "290",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1742",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1257",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "362",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "944",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "955",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2021",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1083",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "206",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1259",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1114",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "489",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "898",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "899",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1877",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1426",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2121",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1883",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2174",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2176",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2182",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2193",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1849",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1998",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2156",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2169",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2170",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1070",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1208",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1509",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1628",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "273",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "758",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1999",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2068",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "660",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1496",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "721",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "930",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1843",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1060",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1549",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "929",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1724",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "437",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1098",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "881",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "464",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "456",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "712",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1425",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1792",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2064",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "548",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2226",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "231",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "329",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1268",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "754",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1942",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1582",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1210",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "861",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "891",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1484",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1627",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "258",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1255",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1350",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1351",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1662",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1341",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1343",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1639",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1876",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "925",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1645",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "948",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1811",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1830",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1854",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1799",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1954",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "476",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "477",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1559",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1938",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1945",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2115",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1429",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1900",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1911",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1918",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2025",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2113",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "293",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1727",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1755",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1010",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1835",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1861",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1941",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "953",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1533",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "998",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "945",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "275",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "542",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2225",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1185",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1415",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "587",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1029",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1460",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1519",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1874",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1943",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1538",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1534",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1668",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1887",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1180",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1389",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1316",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "599",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1624",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1395",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "458",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "681",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1760",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1423",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1836",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1871",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1462",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1840",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1686",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1699",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1706",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1845",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1711",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1714",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1796",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1948",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1987",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2043",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2102",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1165",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2163",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1023",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1726",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2048",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2050",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2072",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2075",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1875",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2134",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1568",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "847",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "411",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1589",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1990",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2014",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1815",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1837",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1846",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1946",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1952",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1992",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2270",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2271",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2281",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2291",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2252",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2253",
		"AssocTypeID" : -4
	},
	{
		"AssocCode" : "2292",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2312",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2265",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2308",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2117",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2153",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1166",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1175",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1814",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1783",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1440",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1477",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "713",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "767",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1890",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1802",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2067",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1831",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1243",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "639",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2209",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1091",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1604",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1045",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1020",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1841",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1851",
		"AssocTypeID" : -4
	},
	{
		"AssocCode" : "1862",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1034",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "590",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1369",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1995",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1693",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1709",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1710",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1712",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1713",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1787",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1823",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1972",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1288",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1289",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1290",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1291",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1292",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1293",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "519",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "532",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "514",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "475",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1353",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "358",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1817",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "867",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1718",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1916",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1921",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2023",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2221",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1609",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1847",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "1612",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "374",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1753",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1641",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2059",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "687",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1677",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "405",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1238",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1308",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "1266",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "1309",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2222",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2315",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2214",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2336",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2324",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2314",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2317",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2320",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2321",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2323",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2328",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "ABC1",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2313",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "ABC1",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2333",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2337",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2338",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2319",
		"AssocTypeID" : -99
	},
	{
		"AssocCode" : "2339",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2322",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2346",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2340",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2329",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2342",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2344",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2331",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2332",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2341",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2325",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2334",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2350",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2348",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2351",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2345",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2326",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2327",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2349",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2335",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2355",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2358",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2356",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2357",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2343",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "Model-NASH",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "Model-AUG",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "Model-BHAM",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "Model-SANT",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "Model-NAP",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "Model-FAIR",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "2353",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2352",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2361",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2363",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "Model-SAM",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "2365",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2362",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2366",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2359",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2347",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2364",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2409",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2410",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2411",
		"AssocTypeID" : -4
	},
	{
		"AssocCode" : "2412",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2413",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2377",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2414",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2378",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2379",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2416",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2380",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2417",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2418",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2381",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2419",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2382",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2383",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2384",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2420",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2385",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2386",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2387",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2388",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2421",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2422",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2423",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2389",
		"AssocTypeID" : 2
	},
	{
		"AssocCode" : "2424",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2525",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2390",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2391",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2392",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2393",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2394",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2395",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2396",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2397",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2398",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2399",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2400",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2401",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2402",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2403",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2404",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2426",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2427",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2428",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2405",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2406",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2407",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2408",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2429",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2430",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2431",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2432",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2438",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2433",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2434",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2435",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2437",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2436",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2425",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2415",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2360",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2360",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2367",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2369",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2442",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2372",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2368",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2439",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2373",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2375",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2444",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2370",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2443",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2442",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2440",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2441",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2129",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2374",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2371",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2446",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2445",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2447",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2451",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "Model-DEST",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "2448",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2452",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2131",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2130",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2450",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2453",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2454",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2456",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2457",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2458",
		"AssocTypeID" : 2
	},
	{
		"AssocCode" : "2459",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2460",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2467",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2462",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2455",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2469",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2463",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2449",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2461",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2464",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2470",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2468",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2471",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2466",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2473",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2472",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2477",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2476",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2465",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2475",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2474",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2479",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2481",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2480",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2482",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2483",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2478",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2484",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2490",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2489",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2491",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2486",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2492",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2493",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2487",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2494",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2495",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2485",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2496",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2488",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2497",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2498",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2499",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2500",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2501",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2505",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2504",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2506",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2503",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2508",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "9999",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "9998",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2513",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2511",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2510",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2507",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2514",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2502",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2512",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2518",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2515",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2517",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2520",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2519",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2522",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2509",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2523",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2525",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2516",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2530",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2527",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2529",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2528",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2524",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2532",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2531",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2526",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2521",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2537",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2533",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2538",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2534",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2543",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2542",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2535",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2545",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2553",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2551",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2555",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2554",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2552",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2549",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2550",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2561",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2541",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2564",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2560",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2565",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2562",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2563",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2546",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2548",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2567",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2568",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2557",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2570",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2575",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2540",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2569",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2573",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2536",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2574",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2571",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2572",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2576",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2580",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2581",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2583",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2577",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2579",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2539",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2566",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2588",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2582",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2589",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2587",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2584",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2590",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2591",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2598",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2593",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2592",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2586",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2585",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2599",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2597",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2603",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2602",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2601",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2594",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2605",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2595",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2578",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2604",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2544",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2606",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2607",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2610",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2613",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2600",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2611",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2608",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2614",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2615",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2559",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2618",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2612",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2609",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2617",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2596",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2616",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "Model-MS",
		"AssocTypeID" : -9
	},
	{
		"AssocCode" : "2620",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2619",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2622",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2621",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2547",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2624",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2623",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2625",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2629",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2628",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2633",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2632",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2630",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2631",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2558",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2634",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2636",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2640",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2642",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2626",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2639",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2635",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2638",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2641",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2637",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2645",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2644",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2647",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2646",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2649",
		"AssocTypeID" : -5
	},
	{
		"AssocCode" : "2652",
		"AssocTypeID" : -2
	},
	{
		"AssocCode" : "2650",
		"AssocTypeID" : -1
	},
	{
		"AssocCode" : "2654",
		"AssocTypeID" : -5
	}
    ]

    count = 0
    for record in data :
        if record['AssocCode'].isdigit() :
            property_obj = Property.objects.filter(property_code=record['AssocCode']).first()
            if property_obj :
                count += 1
                property_obj.assoc_type_id = record['AssocTypeID']
                property_obj.save()
    print(count)



def add_association_market() :

	data = [
		{"association_code": 1226, "market": "Augusta"},
		{"association_code": 334, "market": "Atlanta"},
		{"association_code": 2114, "market": "Atlanta"},
		{"association_code": 1471, "market": "Atlanta"},
		{"association_code": 1534, "market": "Atlanta"},
		{"association_code": 1847, "market": "Atlanta"},
		{"association_code": 1525, "market": "Atlanta"},
		{"association_code": 585, "market": "Atlanta"},
		{"association_code": 1255, "market": "Atlanta"},
		{"association_code": 1430, "market": "Atlanta"},
		{"association_code": 1375, "market": "Atlanta"},
		{"association_code": 2450, "market": "Atlanta"},
		{"association_code": 730, "market": "Atlanta"},
		{"association_code": 1549, "market": "Atlanta"},
		{"association_code": 1905, "market": "Santa Rosa"},
		{"association_code": 258, "market": "Atlanta"},
		{"association_code": 1484, "market": "Atlanta"},
		{"association_code": 1571, "market": "Atlanta"},
		{"association_code": 286, "market": "Atlanta"},
		{"association_code": 850, "market": "Atlanta"},
		{"association_code": 2091, "market": "Atlanta"},
		{"association_code": 1233, "market": "Atlanta"},
		{"association_code": 1907, "market": "Santa Rosa"},
		{"association_code": 1919, "market": "Santa Rosa"},
		{"association_code": 2363, "market": "Atlanta"},
		{"association_code": 1849, "market": "Atlanta"},
		{"association_code": 2531, "market": "Atlanta"},
		{"association_code": 1999, "market": "Atlanta"},
		{"association_code": 2169, "market": "Atlanta"},
		{"association_code": 2361, "market": "Atlanta"},
		{"association_code": 2156, "market": "Atlanta"},
		{"association_code": 2277, "market": "Fairhope"},
		{"association_code": 1123, "market": "Atlanta"},
		{"association_code": 543, "market": "Atlanta"},
		{"association_code": 2045, "market": "Atlanta"},
		{"association_code": 285, "market": "Atlanta"},
		{"association_code": 1803, "market": "Atlanta"},
		{"association_code": 1650, "market": "Atlanta"},
		{"association_code": 447, "market": "Atlanta"},
		{"association_code": 2339, "market": "Birmingham"},
		{"association_code": 2487, "market": "Birmingham"},
		{"association_code": 1093, "market": "Atlanta"},
		{"association_code": 2505, "market": "Birmingham"},
		{"association_code": 380, "market": "Atlanta"},
		{"association_code": 324, "market": "Atlanta"},
		{"association_code": 2206, "market": "Atlanta"},
		{"association_code": 2488, "market": "Birmingham"},
		{"association_code": 2442, "market": "Santa Rosa"},
		{"association_code": 1760, "market": "Atlanta"},
		{"association_code": 2518, "market": "Atlanta"},
		{"association_code": 1814, "market": "Atlanta"},
		{"association_code": 1750, "market": "Nashville"},
		{"association_code": 1526, "market": "Atlanta"},
		{"association_code": 1970, "market": "Atlanta"},
		{"association_code": 1296, "market": "Atlanta"},
		{"association_code": 639, "market": "Atlanta"},
		{"association_code": 1108, "market": "Atlanta"},
		{"association_code": 1058, "market": "Nashville"},
		{"association_code": 518, "market": "Atlanta"},
		{"association_code": 1389, "market": "Atlanta"},
		{"association_code": 1874, "market": "Atlanta"},
		{"association_code": 2127, "market": "Nashville"},
		{"association_code": 1579, "market": "Atlanta"},
		{"association_code": 2380, "market": "Destin"},
		{"association_code": 1166, "market": "Nashville"},
		{"association_code": 2508, "market": "Atlanta"},
		{"association_code": 1177, "market": "Atlanta"},
		{"association_code": 1223, "market": "Atlanta"},
		{"association_code": 2461, "market": "Atlanta"},
		{"association_code": 891, "market": "Atlanta"},
		{"association_code": 1372, "market": "Nashville"},
		{"association_code": 1793, "market": "Atlanta"},
		{"association_code": 982, "market": "Atlanta"},
		{"association_code": 2489, "market": "Atlanta"},
		{"association_code": 2574, "market": "Atlanta"},
		{"association_code": 2176, "market": "Naples"},
		{"association_code": 2181, "market": "Naples"},
		{"association_code": 2213, "market": "Naples"},
		{"association_code": 2192, "market": "Naples"},
		{"association_code": 2204, "market": "Naples"},
		{"association_code": 2338, "market": "Naples"},
		{"association_code": 2337, "market": "Naples"},
		{"association_code": 2061, "market": "Atlanta"},
		{"association_code": 275, "market": "Atlanta"},
		{"association_code": 571, "market": "Atlanta"},
		{"association_code": 775, "market": "Atlanta"},
		{"association_code": 1052, "market": "Atlanta"},
		{"association_code": 2149, "market": "Atlanta"},
		{"association_code": 2148, "market": "Atlanta"},
		{"association_code": 2147, "market": "Atlanta"},
		{"association_code": 2002, "market": "Atlanta"},
		{"association_code": 2324, "market": "Atlanta"},
		{"association_code": 293, "market": "Atlanta"},
		{"association_code": 971, "market": "Atlanta"},
		{"association_code": 1025, "market": "Atlanta"},
		{"association_code": 1649, "market": "Atlanta"},
		{"association_code": 2000, "market": "Atlanta"},
		{"association_code": 1790, "market": "Atlanta"},
		{"association_code": 1386, "market": "Atlanta"},
		{"association_code": 1035, "market": "Atlanta"},
		{"association_code": 1135, "market": "Atlanta"},
		{"association_code": 472, "market": "Atlanta"},
		{"association_code": 507, "market": "Atlanta"},
		{"association_code": 1151, "market": "Atlanta"},
		{"association_code": 1923, "market": "Santa Rosa"},
		{"association_code": 2428, "market": "Destin"},
		{"association_code": 2113, "market": "Santa Rosa"},
		{"association_code": 2468, "market": "Atlanta"},
		{"association_code": 1920, "market": "Santa Rosa"},
		{"association_code": 1741, "market": "Atlanta"},
		{"association_code": 582, "market": "Atlanta"},
		{"association_code": 2082, "market": "Atlanta"},
		{"association_code": 1158, "market": "Atlanta"},
		{"association_code": 273, "market": "Atlanta"},
		{"association_code": 291, "market": "Atlanta"},
		{"association_code": 2497, "market": "Birmingham"},
		{"association_code": 2448, "market": "Birmingham"},
		{"association_code": 1764, "market": "Birmingham"},
		{"association_code": 246, "market": "Atlanta"},
		{"association_code": 247, "market": "Atlanta"},
		{"association_code": 638, "market": "Atlanta"},
		{"association_code": 2474, "market": "Birmingham"},
		{"association_code": 867, "market": "Atlanta"},
		{"association_code": 1071, "market": "Atlanta"},
		{"association_code": 1902, "market": "Santa Rosa"},
		{"association_code": 1597, "market": "Atlanta"},
		{"association_code": 393, "market": "Atlanta"},
		{"association_code": 1441, "market": "Atlanta"},
		{"association_code": 967, "market": "Atlanta"},
		{"association_code": 1869, "market": "Atlanta"},
		{"association_code": 333, "market": "Atlanta"},
		{"association_code": 2017, "market": "Atlanta"},
		{"association_code": 1620, "market": "Atlanta"},
		{"association_code": 2445, "market": "Atlanta"},
		{"association_code": 1376, "market": "Atlanta"},
		{"association_code": 2015, "market": "Atlanta"},
		{"association_code": 2214, "market": "Atlanta"},
		{"association_code": 1132, "market": "Atlanta"},
		{"association_code": 945, "market": "Atlanta"},
		{"association_code": 1600, "market": "Atlanta"},
		{"association_code": 1564, "market": "Atlanta"},
		{"association_code": 2360, "market": "Birmingham"},
		{"association_code": 1208, "market": "Atlanta"},
		{"association_code": 2224, "market": "Birmingham"},
		{"association_code": 1724, "market": "Atlanta"},
		{"association_code": 2456, "market": "Destin"},
		{"association_code": 1932, "market": "Santa Rosa"},
		{"association_code": 476, "market": "Atlanta"},
		{"association_code": 477, "market": "Atlanta"},
		{"association_code": 1165, "market": "Atlanta"},
		{"association_code": 1892, "market": "Nashville"},
		{"association_code": 1777, "market": "Atlanta"},
		{"association_code": 681, "market": "Atlanta"},
		{"association_code": 2273, "market": "Fairhope"},
		{"association_code": 1234, "market": "Atlanta"},
		{"association_code": 1470, "market": "Atlanta"},
		{"association_code": 1853, "market": "Nashville"},
		{"association_code": 2255, "market": "Fairhope"},
		{"association_code": 2347, "market": "Nashville"},
		{"association_code": 1755, "market": "Atlanta"},
		{"association_code": 1761, "market": "Atlanta"},
		{"association_code": 1514, "market": "Atlanta"},
		{"association_code": 1885, "market": "Atlanta"},
		{"association_code": 590, "market": "Atlanta"},
		{"association_code": 1991, "market": "Atlanta"},
		{"association_code": 1751, "market": "Atlanta"},
		{"association_code": 680, "market": "Atlanta"},
		{"association_code": 1327, "market": "Nashville"},
		{"association_code": 1852, "market": "Nashville"},
		{"association_code": 2345, "market": "Atlanta"},
		{"association_code": 435, "market": "Atlanta"},
		{"association_code": 436, "market": "Atlanta"},
		{"association_code": 1668, "market": "Atlanta"},
		{"association_code": 1429, "market": "Atlanta"},
		{"association_code": 1640, "market": "Atlanta"},
		{"association_code": 1908, "market": "Santa Rosa"},
		{"association_code": 1211, "market": "Atlanta"},
		{"association_code": 1397, "market": "Atlanta"},
		{"association_code": 405, "market": "Atlanta"},
		{"association_code": 1091, "market": "Atlanta"},
		{"association_code": 2122, "market": "Atlanta"},
		{"association_code": 1107, "market": "Atlanta"},
		{"association_code": 1169, "market": "Atlanta"},
		{"association_code": 2174, "market": "Naples"},
		{"association_code": 1839, "market": "Atlanta"},
		{"association_code": 1787, "market": "Birmingham"},
		{"association_code": 384, "market": "Atlanta"},
		{"association_code": 517, "market": "Atlanta"},
		{"association_code": 2471, "market": "Fairhope"},
		{"association_code": 1581, "market": "Atlanta"},
		{"association_code": 1573, "market": "Atlanta"},
		{"association_code": 1687, "market": "Birmingham"},
		{"association_code": 1832, "market": "Birmingham"},
		{"association_code": 562, "market": "Atlanta"},
		{"association_code": 1693, "market": "Birmingham"},
		{"association_code": 1694, "market": "Birmingham"},
		{"association_code": 1449, "market": "Atlanta"},
		{"association_code": 1809, "market": "Atlanta"},
		{"association_code": 2510, "market": "Birmingham"},
		{"association_code": 2504, "market": "Atlanta"},
		{"association_code": 2252, "market": "Fairhope"},
		{"association_code": 2253, "market": "Fairhope"},
		{"association_code": 2386, "market": "Destin"},
		{"association_code": 1637, "market": "Atlanta"},
		{"association_code": 1739, "market": "Atlanta"},
		{"association_code": 2327, "market": "Birmingham"},
		{"association_code": 2049, "market": "Nashville"},
		{"association_code": 265, "market": "Atlanta"},
		{"association_code": 1509, "market": "Atlanta"},
		{"association_code": 1810, "market": "Atlanta"},
		{"association_code": 2038, "market": "Atlanta"},
		{"association_code": 2521, "market": "Atlanta"},
		{"association_code": 1983, "market": "Birmingham"},
		{"association_code": 2399, "market": "Destin"},
		{"association_code": 1689, "market": "Birmingham"},
		{"association_code": 1282, "market": "Atlanta"},
		{"association_code": 1273, "market": "Atlanta"},
		{"association_code": 2390, "market": "Destin"},
		{"association_code": 2502, "market": "Fairhope"},
		{"association_code": 2412, "market": "Destin"},
		{"association_code": 2088, "market": "Atlanta"},
		{"association_code": 1884, "market": "Nashville"},
		{"association_code": 2511, "market": "Atlanta"},
		{"association_code": 2077, "market": "Atlanta"},
		{"association_code": 670, "market": "Atlanta"},
		{"association_code": 2366, "market": "Atlanta"},
		{"association_code": 2020, "market": "Birmingham"},
		{"association_code": 2314, "market": "Atlanta"},
		{"association_code": 2503, "market": "Atlanta"},
		{"association_code": 2054, "market": "Atlanta"},
		{"association_code": 2157, "market": "Atlanta"},
		{"association_code": 996, "market": "Atlanta"},
		{"association_code": 2055, "market": "Atlanta"},
		{"association_code": 2500, "market": "Atlanta"},
		{"association_code": 2499, "market": "Atlanta"},
		{"association_code": 1973, "market": "Atlanta"},
		{"association_code": 1961, "market": "Atlanta"},
		{"association_code": 871, "market": "Atlanta"},
		{"association_code": 1819, "market": "Santa Rosa"},
		{"association_code": 2400, "market": "Destin"},
		{"association_code": 2047, "market": "Santa Rosa"},
		{"association_code": 1698, "market": "Birmingham"},
		{"association_code": 782, "market": "Atlanta"},
		{"association_code": 2408, "market": "Destin"},
		{"association_code": 2409, "market": "Destin"},
		{"association_code": 2043, "market": "Birmingham"},
		{"association_code": 2329, "market": "Nashville"},
		{"association_code": 991, "market": "Atlanta"},
		{"association_code": 2520, "market": "Destin"},
		{"association_code": 2152, "market": "Birmingham"},
		{"association_code": 1700, "market": "Birmingham"},
		{"association_code": 1203, "market": "Nashville"},
		{"association_code": 2023, "market": "Santa Rosa"},
		{"association_code": 1172, "market": "Nashville"},
		{"association_code": 1175, "market": "Nashville"},
		{"association_code": 1332, "market": "Atlanta"},
		{"association_code": 2524, "market": "Atlanta"},
		{"association_code": 1770, "market": "Atlanta"},
		{"association_code": 451, "market": "Atlanta"},
		{"association_code": 1217, "market": "Augusta"},
		{"association_code": 1986, "market": "Nashville"},
		{"association_code": 2102, "market": "Birmingham"},
		{"association_code": 2528, "market": "Nashville"},
		{"association_code": 847, "market": "Atlanta"},
		{"association_code": 2006, "market": "Birmingham"},
		{"association_code": 2532, "market": "Destin"},
		{"association_code": 1765, "market": "Birmingham"},
		{"association_code": 1399, "market": "Atlanta"},
		{"association_code": 1686, "market": "Birmingham"},
		{"association_code": 2516, "market": "Atlanta"},
		{"association_code": 1029, "market": "Atlanta"},
		{"association_code": 2019, "market": "Santa Rosa"},
		{"association_code": 1261, "market": "Atlanta"},
		{"association_code": 1745, "market": "Atlanta"},
		{"association_code": 232, "market": "Atlanta"},
		{"association_code": 1862, "market": "Atlanta"},
		{"association_code": 1774, "market": "Atlanta"},
		{"association_code": 1219, "market": "Augusta"},
		{"association_code": 2483, "market": "Atlanta"},
		{"association_code": 1717, "market": "Birmingham"},
		{"association_code": 1752, "market": "Atlanta"},
		{"association_code": 2438, "market": "Destin"},
		{"association_code": 2491, "market": "Atlanta"},
		{"association_code": 2033, "market": "Birmingham"},
		{"association_code": 2515, "market": "Atlanta"},
		{"association_code": 2513, "market": "Fairhope"},
		{"association_code": 1714, "market": "Birmingham"},
		{"association_code": 2418, "market": "Destin"},
		{"association_code": 1246, "market": "Nashville"},
		{"association_code": 2519, "market": "Atlanta"},
		{"association_code": 2530, "market": "Atlanta"},
		{"association_code": 1893, "market": "Atlanta"},
		{"association_code": 1891, "market": "Atlanta"},
		{"association_code": 2435, "market": "Destin"},
		{"association_code": 1796, "market": "Birmingham"},
		{"association_code": 2089, "market": "Atlanta"},
		{"association_code": 587, "market": "Atlanta"},
		{"association_code": 1951, "market": "Atlanta"},
		{"association_code": 1173, "market": "Atlanta"},
		{"association_code": 633, "market": "Atlanta"},
		{"association_code": 2482, "market": "Atlanta"},
		{"association_code": 1197, "market": "Atlanta"},
		{"association_code": 2481, "market": "Atlanta"},
		{"association_code": 1070, "market": "Atlanta"},
		{"association_code": 2621, "market": "Birmingham"},
		{"association_code": 1984, "market": "Atlanta"},
		{"association_code": 560, "market": "Atlanta"},
		{"association_code": 353, "market": "Atlanta"},
		{"association_code": 2320, "market": "Atlanta"},
		{"association_code": 1865, "market": "Atlanta"},
		{"association_code": 1398, "market": "Atlanta"},
		{"association_code": 1185, "market": "Atlanta"},
		{"association_code": 1545, "market": "Atlanta"},
		{"association_code": 1942, "market": "Atlanta"},
		{"association_code": 1599, "market": "Atlanta"},
		{"association_code": 1034, "market": "Atlanta"},
		{"association_code": 1844, "market": "Atlanta"},
		{"association_code": 1628, "market": "Atlanta"},
		{"association_code": 1331, "market": "Atlanta"},
		{"association_code": 2276, "market": "Fairhope"},
		{"association_code": 2302, "market": "Fairhope"},
		{"association_code": 2022, "market": "Birmingham"},
		{"association_code": 751, "market": "Atlanta"},
		{"association_code": 826, "market": "Atlanta"},
		{"association_code": 1378, "market": "Atlanta"},
		{"association_code": 1145, "market": "Atlanta"},
		{"association_code": 1990, "market": "Birmingham"},
		{"association_code": 1718, "market": "Birmingham"},
		{"association_code": 2272, "market": "Fairhope"},
		{"association_code": 1841, "market": "Atlanta"},
		{"association_code": 627, "market": "Atlanta"},
		{"association_code": 1144, "market": "Atlanta"},
		{"association_code": 789, "market": "Atlanta"},
		{"association_code": 1805, "market": "Atlanta"},
		{"association_code": 1243, "market": "Atlanta"},
		{"association_code": 1510, "market": "Atlanta"},
		{"association_code": 2085, "market": "Atlanta"},
		{"association_code": 2209, "market": "Atlanta"},
		{"association_code": 1797, "market": "Atlanta"},
		{"association_code": 1672, "market": "Atlanta"},
		{"association_code": 2323, "market": "Birmingham"},
		{"association_code": 2030, "market": "Birmingham"},
		{"association_code": 1971, "market": "Atlanta"},
		{"association_code": 2051, "market": "Atlanta"},
		{"association_code": 288, "market": "Atlanta"},
		{"association_code": 1336, "market": "Atlanta"},
		{"association_code": 812, "market": "Atlanta"},
		{"association_code": 588, "market": "Atlanta"},
		{"association_code": 1402, "market": "Atlanta"},
		{"association_code": 1938, "market": "Atlanta"},
		{"association_code": 568, "market": "Atlanta"},
		{"association_code": 1444, "market": "Atlanta"},
		{"association_code": 1930, "market": "Birmingham"},
		{"association_code": 461, "market": "Atlanta"},
		{"association_code": 1705, "market": "Birmingham"},
		{"association_code": 538, "market": "Atlanta"},
		{"association_code": 1831, "market": "Atlanta"},
		{"association_code": 1210, "market": "Atlanta"},
		{"association_code": 1511, "market": "Atlanta"},
		{"association_code": 1835, "market": "Atlanta"},
		{"association_code": 1713, "market": "Birmingham"},
		{"association_code": 1972, "market": "Birmingham"},
		{"association_code": 1020, "market": "Atlanta"},
		{"association_code": 1553, "market": "Atlanta"},
		{"association_code": 2111, "market": "Atlanta"},
		{"association_code": 1792, "market": "Atlanta"},
		{"association_code": 1922, "market": "Santa Rosa"},
		{"association_code": 687, "market": "Atlanta"},
		{"association_code": 1460, "market": "Atlanta"},
		{"association_code": 953, "market": "Atlanta"},
		{"association_code": 1067, "market": "Atlanta"},
		{"association_code": 1681, "market": "Atlanta"},
		{"association_code": 1533, "market": "Atlanta"},
		{"association_code": 1010, "market": "Atlanta"},
		{"association_code": 1861, "market": "Atlanta"},
		{"association_code": 1941, "market": "Atlanta"},
		{"association_code": 592, "market": "Atlanta"},
		{"association_code": 565, "market": "Atlanta"},
		{"association_code": 1721, "market": "Atlanta"},
		{"association_code": 1960, "market": "Atlanta"},
		{"association_code": 1574, "market": "Atlanta"},
		{"association_code": 2251, "market": "Fairhope"},
		{"association_code": 1895, "market": "Santa Rosa"},
		{"association_code": 1898, "market": "Santa Rosa"},
		{"association_code": 2065, "market": "Santa Rosa"},
		{"association_code": 1924, "market": "Santa Rosa"},
		{"association_code": 2011, "market": "Atlanta"},
		{"association_code": 2229, "market": "Fairhope"},
		{"association_code": 1174, "market": "Atlanta"},
		{"association_code": 1443, "market": "Atlanta"},
		{"association_code": 245, "market": "Atlanta"},
		{"association_code": 1006, "market": "Atlanta"},
		{"association_code": 1395, "market": "Atlanta"},
		{"association_code": 2268, "market": "Fairhope"},
		{"association_code": 2477, "market": "Atlanta"},
		{"association_code": 1423, "market": "Atlanta"},
		{"association_code": 840, "market": "Atlanta"},
		{"association_code": 2112, "market": "Atlanta"},
		{"association_code": 2231, "market": "Fairhope"},
		{"association_code": 1442, "market": "Atlanta"},
		{"association_code": 1279, "market": "Atlanta"},
		{"association_code": 2142, "market": "Atlanta"},
		{"association_code": 805, "market": "Atlanta"},
		{"association_code": 2117, "market": "Nashville"},
		{"association_code": 450, "market": "Atlanta"},
		{"association_code": 1836, "market": "Atlanta"},
		{"association_code": 458, "market": "Atlanta"},
		{"association_code": 1462, "market": "Atlanta"},
		{"association_code": 1871, "market": "Atlanta"},
		{"association_code": 2086, "market": "Atlanta"},
		{"association_code": 1316, "market": "Atlanta"},
		{"association_code": 1529, "market": "Atlanta"},
		{"association_code": 955, "market": "Atlanta"},
		{"association_code": 362, "market": "Atlanta"},
		{"association_code": 1083, "market": "Atlanta"},
		{"association_code": 1742, "market": "Atlanta"},
		{"association_code": 944, "market": "Atlanta"},
		{"association_code": 367, "market": "Atlanta"},
		{"association_code": 1257, "market": "Atlanta"},
		{"association_code": 1722, "market": "Atlanta"},
		{"association_code": 1964, "market": "Birmingham"},
		{"association_code": 2348, "market": "Atlanta"},
		{"association_code": 2125, "market": "Atlanta"},
		{"association_code": 864, "market": "Atlanta"},
		{"association_code": 468, "market": "Atlanta"},
		{"association_code": 2115, "market": "Atlanta"},
		{"association_code": 2041, "market": "Atlanta"},
		{"association_code": 464, "market": "Atlanta"},
		{"association_code": 465, "market": "Atlanta"},
		{"association_code": 1638, "market": "Atlanta"},
		{"association_code": 1947, "market": "Atlanta"},
		{"association_code": 727, "market": "Atlanta"},
		{"association_code": 1085, "market": "Atlanta"},
		{"association_code": 2562, "market": "Atlanta"},
		{"association_code": 1643, "market": "Atlanta"},
		{"association_code": 2126, "market": "Atlanta"},
		{"association_code": 1473, "market": "Atlanta"},
		{"association_code": 1953, "market": "Nashville"},
		{"association_code": 2285, "market": "Fairhope"},
		{"association_code": 2249, "market": "Fairhope"},
		{"association_code": 2223, "market": "Atlanta"},
		{"association_code": 1019, "market": "Atlanta"},
		{"association_code": 833, "market": "Atlanta"},
		{"association_code": 1528, "market": "Atlanta"},
		{"association_code": 2266, "market": "Fairhope"},
		{"association_code": 2298, "market": "Fairhope"},
		{"association_code": 2284, "market": "Fairhope"},
		{"association_code": 1859, "market": "Atlanta"},
		{"association_code": 1762, "market": "Atlanta"},
		{"association_code": 597, "market": "Atlanta"},
		{"association_code": 2057, "market": "Atlanta"},
		{"association_code": 2328, "market": "Atlanta"},
		{"association_code": 234, "market": "Atlanta"},
		{"association_code": 813, "market": "Atlanta"},
		{"association_code": 2013, "market": "Atlanta"},
		{"association_code": 1013, "market": "Atlanta"},
		{"association_code": 318, "market": "Atlanta"},
		{"association_code": 2490, "market": "Atlanta"},
		{"association_code": 1563, "market": "Atlanta"},
		{"association_code": 995, "market": "Atlanta"},
		{"association_code": 1662, "market": "Atlanta"},
		{"association_code": 1641, "market": "Atlanta"},
		{"association_code": 2059, "market": "Atlanta"},
		{"association_code": 1045, "market": "Atlanta"},
		{"association_code": 460, "market": "Atlanta"},
		{"association_code": 1604, "market": "Atlanta"},
		{"association_code": 766, "market": "Atlanta"},
		{"association_code": 1312, "market": "Atlanta"},
		{"association_code": 869, "market": "Atlanta"},
		{"association_code": 274, "market": "Atlanta"},
		{"association_code": 2343, "market": "Atlanta"},
		{"association_code": 2526, "market": "Atlanta"},
		{"association_code": 1064, "market": "Atlanta"},
		{"association_code": 1417, "market": "Atlanta"},
		{"association_code": 2063, "market": "Atlanta"},
		{"association_code": 369, "market": "Atlanta"},
		{"association_code": 777, "market": "Atlanta"},
		{"association_code": 814, "market": "Atlanta"},
		{"association_code": 2326, "market": "Atlanta"},
		{"association_code": 2261, "market": "Fairhope"},
		{"association_code": 1669, "market": "Atlanta"},
		{"association_code": 1148, "market": "Atlanta"},
		{"association_code": 1731, "market": "Atlanta"},
		{"association_code": 1772, "market": "Nashville"},
		{"association_code": 1200, "market": "Nashville"},
		{"association_code": 374, "market": "Atlanta"},
		{"association_code": 1727, "market": "Atlanta"},
		{"association_code": 1816, "market": "Atlanta"},
		{"association_code": 2153, "market": "Nashville"},
		{"association_code": 881, "market": "Atlanta"},
		{"association_code": 1317, "market": "Atlanta"},
		{"association_code": 428, "market": "Atlanta"},
		{"association_code": 1591, "market": "Atlanta"},
		{"association_code": 1958, "market": "Atlanta"},
		{"association_code": 207, "market": "Atlanta"},
		{"association_code": 569, "market": "Atlanta"},
		{"association_code": 1277, "market": "Atlanta"},
		{"association_code": 244, "market": "Atlanta"},
		{"association_code": 1308, "market": "Atlanta"},
		{"association_code": 1078, "market": "Atlanta"},
		{"association_code": 961, "market": "Atlanta"},
		{"association_code": 932, "market": "Atlanta"},
		{"association_code": 2372, "market": "Atlanta"},
		{"association_code": 1569, "market": "Atlanta"},
		{"association_code": 1738, "market": "Atlanta"},
		{"association_code": 1665, "market": "Atlanta"},
		{"association_code": 1497, "market": "Atlanta"},
		{"association_code": 2514, "market": "Atlanta"},
		{"association_code": 2222, "market": "Birmingham"},
		{"association_code": 2346, "market": "Birmingham"},
		{"association_code": 1677, "market": "Atlanta"},
		{"association_code": 970, "market": "Atlanta"},
		{"association_code": 2303, "market": "Fairhope"},
		{"association_code": 2124, "market": "Atlanta"},
		{"association_code": 235, "market": "Atlanta"},
		{"association_code": 1155, "market": "Atlanta"},
		{"association_code": 1820, "market": "Atlanta"},
		{"association_code": 723, "market": "Atlanta"},
		{"association_code": 1699, "market": "Birmingham"},
		{"association_code": 1737, "market": "Atlanta"},
		{"association_code": 381, "market": "Atlanta"},
		{"association_code": 366, "market": "Atlanta"},
		{"association_code": 270, "market": "Atlanta"},
		{"association_code": 1716, "market": "Birmingham"},
		{"association_code": 1652, "market": "Atlanta"},
		{"association_code": 916, "market": "Atlanta"},
		{"association_code": 889, "market": "Atlanta"},
		{"association_code": 2133, "market": "Atlanta"},
		{"association_code": 1748, "market": "Atlanta"},
		{"association_code": 1538, "market": "Atlanta"},
		{"association_code": 1537, "market": "Atlanta"},
		{"association_code": 1415, "market": "Atlanta"},
		{"association_code": 1060, "market": "Atlanta"},
		{"association_code": 1878, "market": "Atlanta"},
		{"association_code": 475, "market": "Atlanta"},
		{"association_code": 576, "market": "Atlanta"},
		{"association_code": 413, "market": "Atlanta"},
		{"association_code": 883, "market": "Atlanta"},
		{"association_code": 1377, "market": "Atlanta"},
		{"association_code": 852, "market": "Atlanta"},
		{"association_code": 1678, "market": "Atlanta"},
		{"association_code": 408, "market": "Atlanta"},
		{"association_code": 1513, "market": "Atlanta"},
		{"association_code": 347, "market": "Atlanta"},
		{"association_code": 1833, "market": "Atlanta"},
		{"association_code": 884, "market": "Atlanta"},
		{"association_code": 1910, "market": "Santa Rosa"},
		{"association_code": 2341, "market": "Atlanta"},
		{"association_code": 791, "market": "Atlanta"},
		{"association_code": 2003, "market": "Atlanta"},
		{"association_code": 1562, "market": "Atlanta"},
		{"association_code": 1352, "market": "Atlanta"},
		{"association_code": 855, "market": "Atlanta"},
		{"association_code": 1458, "market": "Atlanta"},
		{"association_code": 1921, "market": "Santa Rosa"},
		{"association_code": 2385, "market": "Destin"},
		{"association_code": 2421, "market": "Destin"},
		{"association_code": 1224, "market": "Atlanta"},
		{"association_code": 2225, "market": "Atlanta"},
		{"association_code": 2167, "market": "Atlanta"},
		{"association_code": 1808, "market": "Atlanta"},
		{"association_code": 1875, "market": "Atlanta"},
		{"association_code": 412, "market": "Atlanta"},
		{"association_code": 2475, "market": "Birmingham"},
		{"association_code": 2144, "market": "Atlanta"},
		{"association_code": 1463, "market": "Atlanta"},
		{"association_code": 1160, "market": "Atlanta"},
		{"association_code": 1877, "market": "Atlanta"},
		{"association_code": 1180, "market": "Atlanta"},
		{"association_code": 1440, "market": "Atlanta"},
		{"association_code": 2342, "market": "Atlanta"},
		{"association_code": 1890, "market": "Atlanta"},
		{"association_code": 1477, "market": "Atlanta"},
		{"association_code": 713, "market": "Atlanta"},
		{"association_code": 767, "market": "Atlanta"},
		{"association_code": 1794, "market": "Atlanta"},
		{"association_code": 1084, "market": "Atlanta"},
		{"association_code": 2340, "market": "Atlanta"},
		{"association_code": 882, "market": "Atlanta"},
		{"association_code": 433, "market": "Atlanta"},
		{"association_code": 1530, "market": "Atlanta"},
		{"association_code": 931, "market": "Atlanta"},
		{"association_code": 933, "market": "Atlanta"},
		{"association_code": 455, "market": "Atlanta"},
		{"association_code": 2155, "market": "Atlanta"},
		{"association_code": 754, "market": "Atlanta"},
		{"association_code": 957, "market": "Atlanta"},
		{"association_code": 233, "market": "Atlanta"},
		{"association_code": 1347, "market": "Atlanta"},
		{"association_code": 943, "market": "Atlanta"},
		{"association_code": 673, "market": "Atlanta"},
		{"association_code": 1483, "market": "Atlanta"},
		{"association_code": 542, "market": "Atlanta"},
		{"association_code": 310, "market": "Atlanta"},
		{"association_code": 2135, "market": "Atlanta"},
		{"association_code": 2160, "market": "Atlanta"},
		{"association_code": 1268, "market": "Atlanta"},
		{"association_code": 2090, "market": "Atlanta"},
		{"association_code": 2042, "market": "Atlanta"},
		{"association_code": 992, "market": "Atlanta"},
		{"association_code": 1795, "market": "Atlanta"},
		{"association_code": 2512, "market": "Atlanta"},
		{"association_code": 489, "market": "Atlanta"},
		{"association_code": 514, "market": "Atlanta"},
		{"association_code": 731, "market": "Atlanta"},
		{"association_code": 695, "market": "Atlanta"},
		{"association_code": 536, "market": "Atlanta"},
		{"association_code": 272, "market": "Atlanta"},
		{"association_code": 2076, "market": "Atlanta"},
		{"association_code": 734, "market": "Atlanta"},
		{"association_code": 570, "market": "Atlanta"},
		{"association_code": 1088, "market": "Atlanta"},
		{"association_code": 1080, "market": "Atlanta"},
		{"association_code": 2005, "market": "Birmingham"},
		{"association_code": 2039, "market": "Birmingham"},
		{"association_code": 1855, "market": "Birmingham"},
		{"association_code": 806, "market": "Atlanta"},
		{"association_code": 1998, "market": "Atlanta"},
		{"association_code": 1789, "market": "Atlanta"},
		{"association_code": 1333, "market": "Atlanta"},
		{"association_code": 1845, "market": "Birmingham"},
		{"association_code": 1094, "market": "Atlanta"},
		{"association_code": 2004, "market": "Atlanta"},
		{"association_code": 1580, "market": "Atlanta"},
		{"association_code": 229, "market": "Atlanta"},
		{"association_code": 1390, "market": "Atlanta"},
		{"association_code": 2496, "market": "Atlanta"},
		{"association_code": 1917, "market": "Santa Rosa"},
		{"association_code": 2479, "market": "Santa Rosa"},
		{"association_code": 1605, "market": "Atlanta"},
		{"association_code": 2476, "market": "Birmingham"},
		{"association_code": 2453, "market": "Atlanta"},
		{"association_code": 2534, "market": "Atlanta"},
		{"association_code": 1496, "market": "Atlanta"},
		{"association_code": 2552, "market": "Atlanta"},
		{"association_code": 2522, "market": "Atlanta"},
		{"association_code": 1876, "market": "Atlanta"},
		{"association_code": 2101, "market": "Atlanta"},
		{"association_code": 2523, "market": "Atlanta"},
		{"association_code": 2322, "market": "Atlanta"},
		{"association_code": 2317, "market": "Atlanta"},
		{"association_code": 2294, "market": "Fairhope"},
		{"association_code": 1746, "market": "Atlanta"},
		{"association_code": 1556, "market": "Atlanta"},
		{"association_code": 1090, "market": "Atlanta"},
		{"association_code": 256, "market": "Atlanta"},
		{"association_code": 1889, "market": "Atlanta"},
		{"association_code": 1141, "market": "Atlanta"},
		{"association_code": 228, "market": "Atlanta"},
		{"association_code": 2535, "market": "Nashville"},
		{"association_code": 2460, "market": "Birmingham"},
		{"association_code": 242, "market": "Atlanta"},
		{"association_code": 985, "market": "Atlanta"},
		{"association_code": 1639, "market": "Atlanta"},
		{"association_code": 1288, "market": "Atlanta"},
		{"association_code": 1289, "market": "Atlanta"},
		{"association_code": 1290, "market": "Atlanta"},
		{"association_code": 1291, "market": "Atlanta"},
		{"association_code": 1292, "market": "Atlanta"},
		{"association_code": 2537, "market": "Destin"},
		{"association_code": 2538, "market": "Atlanta"},
		{"association_code": 861, "market": "Atlanta"},
		{"association_code": 2034, "market": "Atlanta"},
		{"association_code": 1098, "market": "Atlanta"},
		{"association_code": 2293, "market": "Fairhope"},
		{"association_code": 2300, "market": "Fairhope"},
		{"association_code": 2551, "market": "Destin"},
		{"association_code": 1293, "market": "Atlanta"},
		{"association_code": 429, "market": "Atlanta"},
		{"association_code": 2525, "market": "Destin"},
		{"association_code": 1887, "market": "Birmingham"},
		{"association_code": 2402, "market": "Destin"},
		{"association_code": 1912, "market": "Santa Rosa"},
		{"association_code": 1911, "market": "Santa Rosa"},
		{"association_code": 1906, "market": "Santa Rosa"},
		{"association_code": 2405, "market": "Destin"},
		{"association_code": 1238, "market": "Atlanta"},
		{"association_code": 1334, "market": "Atlanta"},
		{"association_code": 1183, "market": "Atlanta"},
		{"association_code": 2250, "market": "Fairhope"},
		{"association_code": 2312, "market": "Fairhope"},
		{"association_code": 2240, "market": "Fairhope"},
		{"association_code": 2334, "market": "Atlanta"},
		{"association_code": 1602, "market": "Atlanta"},
		{"association_code": 2455, "market": "Atlanta"},
		{"association_code": 354, "market": "Atlanta"},
		{"association_code": 1756, "market": "Atlanta"},
		{"association_code": 1157, "market": "Atlanta"},
		{"association_code": 2554, "market": "Atlanta"},
		{"association_code": 2564, "market": "Fairhope"},
		{"association_code": 1909, "market": "Santa Rosa"},
		{"association_code": 1152, "market": "Atlanta"},
		{"association_code": 1655, "market": "Atlanta"},
		{"association_code": 2542, "market": "Atlanta"},
		{"association_code": 1582, "market": "Atlanta"},
		{"association_code": 2543, "market": "Atlanta"},
		{"association_code": 2296, "market": "Fairhope"},
		{"association_code": 1097, "market": "Atlanta"},
		{"association_code": 1854, "market": "Atlanta"},
		{"association_code": 1969, "market": "Atlanta"},
		{"association_code": 2545, "market": "Atlanta"},
		{"association_code": 1644, "market": "Nashville"},
		{"association_code": 2104, "market": "Atlanta"},
		{"association_code": 711, "market": "Atlanta"},
		{"association_code": 437, "market": "Atlanta"},
		{"association_code": 899, "market": "Atlanta"},
		{"association_code": 898, "market": "Atlanta"},
		{"association_code": 1407, "market": "Atlanta"},
		{"association_code": 1408, "market": "Atlanta"},
		{"association_code": 1656, "market": "Atlanta"},
		{"association_code": 2359, "market": "Atlanta"},
		{"association_code": 2492, "market": "Atlanta"},
		{"association_code": 2493, "market": "Atlanta"},
		{"association_code": 2352, "market": "Atlanta"},
		{"association_code": 924, "market": "Atlanta"},
		{"association_code": 548, "market": "Atlanta"},
		{"association_code": 2094, "market": "Atlanta"},
		{"association_code": 2064, "market": "Atlanta"},
		{"association_code": 2495, "market": "Atlanta"},
		{"association_code": 1850, "market": "Atlanta"},
		{"association_code": 231, "market": "Atlanta"},
		{"association_code": 1330, "market": "Atlanta"},
		{"association_code": 2494, "market": "Atlanta"},
		{"association_code": 1453, "market": "Atlanta"},
		{"association_code": 1346, "market": "Atlanta"},
		{"association_code": 329, "market": "Atlanta"},
		{"association_code": 2444, "market": "Atlanta"},
		{"association_code": 1266, "market": "Atlanta"},
		{"association_code": 2021, "market": "Atlanta"},
		{"association_code": 2436, "market": "Destin"},
		{"association_code": 1883, "market": "Atlanta"},
		{"association_code": 1609, "market": "Atlanta"},
		{"association_code": 488, "market": "Atlanta"},
		{"association_code": 2128, "market": "Atlanta"},
		{"association_code": 2415, "market": "Destin"},
		{"association_code": 1050, "market": "Nashville"},
		{"association_code": 2565, "market": "Atlanta"},
		{"association_code": 2393, "market": "Destin"},
		{"association_code": 1767, "market": "Atlanta"},
		{"association_code": 2501, "market": "Atlanta"},
		{"association_code": 1492, "market": "Atlanta"},
		{"association_code": 828, "market": "Atlanta"},
		{"association_code": 554, "market": "Atlanta"},
		{"association_code": 1263, "market": "Atlanta"},
		{"association_code": 2527, "market": "Atlanta"},
		{"association_code": 1965, "market": "Atlanta"},
		{"association_code": 2008, "market": "Birmingham"},
		{"association_code": 1635, "market": "Atlanta"},
		{"association_code": 1711, "market": "Birmingham"},
		{"association_code": 2419, "market": "Destin"},
		{"association_code": 1881, "market": "Birmingham"},
		{"association_code": 2431, "market": "Destin"},
		{"association_code": 2010, "market": "Atlanta"},
		{"association_code": 494, "market": "Atlanta"},
		{"association_code": 1791, "market": "Atlanta"},
		{"association_code": 2369, "market": "Atlanta"},
		{"association_code": 2550, "market": "Augusta"},
		{"association_code": 503, "market": "Atlanta"},
		{"association_code": 2014, "market": "Santa Rosa"},
		{"association_code": 1447, "market": "Atlanta"},
		{"association_code": 1512, "market": "Atlanta"},
		{"association_code": 2060, "market": "Atlanta"},
		{"association_code": 928, "market": "Atlanta"},
		{"association_code": 1520, "market": "Atlanta"},
		{"association_code": 1688, "market": "Birmingham"},
		{"association_code": 1704, "market": "Birmingham"},
		{"association_code": 1709, "market": "Birmingham"},
		{"association_code": 1710, "market": "Birmingham"},
		{"association_code": 2046, "market": "Santa Rosa"},
		{"association_code": 1918, "market": "Santa Rosa"},
		{"association_code": 2517, "market": "Destin"},
		{"association_code": 1952, "market": "Santa Rosa"},
		{"association_code": 2146, "market": "Atlanta"},
		{"association_code": 1661, "market": "Atlanta"},
		{"association_code": 2467, "market": "Atlanta"},
		{"association_code": 2553, "market": "Fairhope"},
		{"association_code": 2549, "market": "Atlanta"},
		{"association_code": 1900, "market": "Santa Rosa"},
		{"association_code": 1459, "market": "Atlanta"},
		{"association_code": 1897, "market": "Santa Rosa"},
		{"association_code": 2394, "market": "Destin"},
		{"association_code": 2430, "market": "Destin"},
		{"association_code": 1802, "market": "Atlanta"},
		{"association_code": 2529, "market": "Atlanta"},
		{"association_code": 2365, "market": "Fairhope"},
		{"association_code": 2388, "market": "Destin"},
		{"association_code": 2414, "market": "Destin"},
		{"association_code": 364, "market": "Atlanta"},
		{"association_code": 1505, "market": "Atlanta"},
		{"association_code": 2116, "market": "Atlanta"},
		{"association_code": 2078, "market": "Atlanta"},
		{"association_code": 532, "market": "Atlanta"},
		{"association_code": 1026, "market": "Atlanta"},
		{"association_code": 1555, "market": "Atlanta"},
		{"association_code": 778, "market": "Atlanta"},
		{"association_code": 1589, "market": "Atlanta"},
		{"association_code": 1719, "market": "Atlanta"},
		{"association_code": 1616, "market": "Atlanta"},
		{"association_code": 1822, "market": "Atlanta"},
		{"association_code": 1682, "market": "Atlanta"},
		{"association_code": 420, "market": "Atlanta"},
		{"association_code": 1807, "market": "Atlanta"},
		{"association_code": 1980, "market": "Atlanta"},
		{"association_code": 1759, "market": "Atlanta"},
		{"association_code": 1846, "market": "Destin"},
		{"association_code": 2387, "market": "Destin"},
		{"association_code": 2429, "market": "Destin"},
		{"association_code": 1817, "market": "Atlanta"},
		{"association_code": 2458, "market": "Atlanta"},
		{"association_code": 2098, "market": "Atlanta"},
		{"association_code": 2396, "market": "Destin"},
		{"association_code": 2473, "market": "Santa Rosa"},
		{"association_code": 2145, "market": "Atlanta"},
		{"association_code": 1811, "market": "Atlanta"},
		{"association_code": 1830, "market": "Atlanta"},
		{"association_code": 1625, "market": "Atlanta"},
		{"association_code": 1409, "market": "Atlanta"},
		{"association_code": 1559, "market": "Atlanta"},
		{"association_code": 519, "market": "Atlanta"},
		{"association_code": 2379, "market": "Destin"},
		{"association_code": 1448, "market": "Nashville"},
		{"association_code": 2151, "market": "Nashville"},
		{"association_code": 2137, "market": "Atlanta"},
		{"association_code": 2053, "market": "Atlanta"},
		{"association_code": 698, "market": "Atlanta"},
		{"association_code": 1139, "market": "Nashville"},
		{"association_code": 1140, "market": "Nashville"},
		{"association_code": 2362, "market": "Atlanta"},
		{"association_code": 2391, "market": "Destin"},
		{"association_code": 2457, "market": "Atlanta"},
		{"association_code": 1946, "market": "Santa Rosa"},
		{"association_code": 1482, "market": "Atlanta"},
		{"association_code": 2103, "market": "Birmingham"},
		{"association_code": 2106, "market": "Nashville"},
		{"association_code": 2406, "market": "Destin"},
		{"association_code": 2416, "market": "Destin"},
		{"association_code": 1867, "market": "Atlanta"},
		{"association_code": 1834, "market": "Atlanta"},
		{"association_code": 986, "market": "Atlanta"},
		{"association_code": 2095, "market": "Birmingham"},
		{"association_code": 1578, "market": "Atlanta"},
		{"association_code": 1925, "market": "Santa Rosa"},
		{"association_code": 1840, "market": "Atlanta"},
		{"association_code": 712, "market": "Atlanta"},
		{"association_code": 2105, "market": "Atlanta"},
		{"association_code": 2509, "market": "Atlanta"},
		{"association_code": 1572, "market": "Atlanta"},
		{"association_code": 1002, "market": "Atlanta"},
		{"association_code": 1978, "market": "Atlanta"},
		{"association_code": 346, "market": "Atlanta"},
		{"association_code": 2120, "market": "Atlanta"},
		{"association_code": 2355, "market": "Santa Rosa"},
		{"association_code": 2398, "market": "Destin"},
		{"association_code": 456, "market": "Atlanta"},
		{"association_code": 1945, "market": "Atlanta"},
		{"association_code": 1976, "market": "Santa Rosa"},
		{"association_code": 660, "market": "Atlanta"},
		{"association_code": 282, "market": "Atlanta"},
		{"association_code": 392, "market": "Atlanta"},
		{"association_code": 2321, "market": "Santa Rosa"},
		{"association_code": 1992, "market": "Santa Rosa"},
		{"association_code": 1916, "market": "Santa Rosa"},
		{"association_code": 1757, "market": "Atlanta"},
		{"association_code": 1007, "market": "Atlanta"},
		{"association_code": 2074, "market": "Birmingham"},
		{"association_code": 1176, "market": "Atlanta"},
		{"association_code": 1577, "market": "Atlanta"},
		{"association_code": 365, "market": "Atlanta"},
		{"association_code": 1623, "market": "Atlanta"},
		{"association_code": 968, "market": "Atlanta"},
		{"association_code": 253, "market": "Atlanta"},
		{"association_code": 1993, "market": "Atlanta"},
		{"association_code": 1240, "market": "Atlanta"},
		{"association_code": 1322, "market": "Atlanta"},
		{"association_code": 445, "market": "Atlanta"},
		{"association_code": 2381, "market": "Destin"},
		{"association_code": 1611, "market": "Atlanta"},
		{"association_code": 2563, "market": "Atlanta"},
		{"association_code": 2044, "market": "Atlanta"},
		{"association_code": 2221, "market": "Atlanta"},
		{"association_code": 1474, "market": "Atlanta"},
		{"association_code": 728, "market": "Atlanta"},
		{"association_code": 1543, "market": "Atlanta"},
		{"association_code": 769, "market": "Atlanta"},
		{"association_code": 564, "market": "Atlanta"},
		{"association_code": 2316, "market": "Atlanta"},
		{"association_code": 1780, "market": "Atlanta"},
		{"association_code": 1405, "market": "Atlanta"},
		{"association_code": 2315, "market": "Fairhope"},
		{"association_code": 2485, "market": "Fairhope"},
		{"association_code": 2275, "market": "Fairhope"},
		{"association_code": 929, "market": "Atlanta"},
		{"association_code": 1256, "market": "Atlanta"},
		{"association_code": 1542, "market": "Atlanta"},
		{"association_code": 699, "market": "Atlanta"},
		{"association_code": 209, "market": "Atlanta"},
		{"association_code": 2484, "market": "Atlanta"},
		{"association_code": 2463, "market": "Atlanta"},
		{"association_code": 1783, "market": "Atlanta"},
		{"association_code": 2478, "market": "Santa Rosa"},
		{"association_code": 2332, "market": "Atlanta"},
		{"association_code": 2099, "market": "Atlanta"},
		{"association_code": 1915, "market": "Santa Rosa"},
		{"association_code": 1896, "market": "Santa Rosa"},
		{"association_code": 2507, "market": "Nashville"},
		{"association_code": 2464, "market": "Nashville"},
		{"association_code": 2465, "market": "Nashville"},
		{"association_code": 2466, "market": "Nashville"},
		{"association_code": 2164, "market": "Atlanta"},
		{"association_code": 2243, "market": "Fairhope"},
		{"association_code": 2083, "market": "Nashville"},
		{"association_code": 1959, "market": "Atlanta"},
		{"association_code": 321, "market": "Atlanta"},
		{"association_code": 1723, "market": "Atlanta"},
		{"association_code": 2107, "market": "Atlanta"},
		{"association_code": 1863, "market": "Atlanta"},
		{"association_code": 2139, "market": "Santa Rosa"},
		{"association_code": 1357, "market": "Augusta"},
		{"association_code": 1657, "market": "Atlanta"},
		{"association_code": 1362, "market": "Augusta"},
		{"association_code": 1586, "market": "Augusta"},
		{"association_code": 1864, "market": "Augusta"},
		{"association_code": 1785, "market": "Augusta"},
		{"association_code": 1944, "market": "Augusta"},
		{"association_code": 1622, "market": "Augusta"},
		{"association_code": 2447, "market": "Augusta"},
		{"association_code": 1642, "market": "Augusta"},
		{"association_code": 1369, "market": "Augusta"},
		{"association_code": 1595, "market": "Augusta"},
		{"association_code": 2036, "market": "Atlanta"},
		{"association_code": 2171, "market": "Santa Rosa"},
		{"association_code": 2331, "market": "Atlanta"},
		{"association_code": 2207, "market": "Augusta"},
		{"association_code": 1882, "market": "Augusta"},
		{"association_code": 485, "market": "Atlanta"},
		{"association_code": 2121, "market": "Atlanta"},
		{"association_code": 1927, "market": "Birmingham"},
		{"association_code": 2161, "market": "Atlanta"},
		{"association_code": 2301, "market": "Fairhope"},
		{"association_code": 2290, "market": "Fairhope"},
		{"association_code": 2279, "market": "Fairhope"},
		{"association_code": 1697, "market": "Birmingham"},
		{"association_code": 998, "market": "Atlanta"},
		{"association_code": 389, "market": "Atlanta"},
		{"association_code": 2417, "market": "Destin"},
		{"association_code": 1214, "market": "Atlanta"},
		{"association_code": 2378, "market": "Destin"},
		{"association_code": 2425, "market": "Destin"},
		{"association_code": 857, "market": "Atlanta"},
		{"association_code": 2118, "market": "Atlanta"},
		{"association_code": 1413, "market": "Atlanta"},
		{"association_code": 1873, "market": "Atlanta"},
		{"association_code": 2024, "market": "Atlanta"},
		{"association_code": 227, "market": "Atlanta"},
		{"association_code": 2307, "market": "Fairhope"},
		{"association_code": 2561, "market": "Nashville"},
		{"association_code": 1324, "market": "Atlanta"},
		{"association_code": 1418, "market": "Atlanta"},
		{"association_code": 1426, "market": "Atlanta"},
		{"association_code": 1468, "market": "Atlanta"},
		{"association_code": 1606, "market": "Nashville"},
		{"association_code": 1629, "market": "Nashville"},
		{"association_code": 1220, "market": "Nashville"},
		{"association_code": 206, "market": "Atlanta"},
		{"association_code": 1259, "market": "Atlanta"},
		{"association_code": 290, "market": "Atlanta"},
		{"association_code": 1726, "market": "Atlanta"},
		{"association_code": 1949, "market": "Atlanta"},
		{"association_code": 1095, "market": "Atlanta"},
		{"association_code": 1776, "market": "Atlanta"},
		{"association_code": 423, "market": "Atlanta"},
		{"association_code": 2212, "market": "Atlanta"},
		{"association_code": 1870, "market": "Atlanta"},
		{"association_code": 2026, "market": "Atlanta"},
		{"association_code": 1388, "market": "Atlanta"},
		{"association_code": 2210, "market": "Atlanta"},
		{"association_code": 1818, "market": "Atlanta"},
		{"association_code": 1425, "market": "Atlanta"},
		{"association_code": 1838, "market": "Atlanta"},
		{"association_code": 281, "market": "Atlanta"},
		{"association_code": 2446, "market": "Atlanta"},
		{"association_code": 598, "market": "Atlanta"},
		{"association_code": 2163, "market": "Atlanta"},
		{"association_code": 1373, "market": "Atlanta"},
		{"association_code": 2472, "market": "Atlanta"},
		{"association_code": 2462, "market": "Atlanta"},
		{"association_code": 2009, "market": "Birmingham"},
		{"association_code": 1676, "market": "Nashville"}
		]	

	count = 0
	for record in data :
		property_obj = Property.objects.filter(property_code=record['association_code']).first()
		if property_obj :
			count += 1
			market = MasterDivision.objects.filter(name=record['market']).first()
			property_obj.market = market
			property_obj.save()
	print(count)