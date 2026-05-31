import json

from agoda_api import AgodaAPI
from jsonpath_ng import parse
import re


def write_sample(file_name, comments):
    with open("./{0}".format(file_name), 'a', encoding='utf-8', errors='ignore') as file1:
        for comment in comments:
            file1.writelines("{0}\t{1}\t{2}\t{3}\t{4}\n".format(
                comment['hotel_review_id'],
                comment['property_id'],
                comment['category'],
                comment['rating'],
                str(comment['review_comments'])
            ))


def write_hotel(file_name, property_id, details):

    plocality = details['openGraphs']['locality']

    locality = ""

    if plocality is not None:
        locality = re.sub(r'[\W]', '_', plocality)

    locality = locality.lower()
    with open("./{0}_{1}".format(locality, file_name), 'a', encoding='utf-8', errors='ignore') as file1:
        file1.writelines("{0}\t{1}\t{2}\t{3}\t{4}\t{5}\t{6}\n".format(
            property_id,
            details['openGraphs']['region'],
            details['openGraphs']['locality'],
            details['openGraphs']['country'],
            "{:.8f}".format(float(details['openGraphs']['latitude'])),
            "{:.8f}".format(float(details['openGraphs']['longitude'])),
            str(details['openGraphs']['hotelName'])
        ))


def extract_all_comments(prop_id, category, review_comments):
    comments = review_comments['comments']
    if len(comments) == 0:
        return None

    agoda_comments = []

    for comment in comments:
        c = re.sub(r'[\||\r\n|\n|\"]', ' ', comment['reviewComments'])

        rating = comment['rating']

        comment_resp = {
            "hotel_review_id": comment['hotelReviewId'],
            "property_id": prop_id,
            "category": category,
            "rating": rating,
            "review_comments": c,
            # "sentiment": sentiment,
        }

        agoda_comments.append(comment_resp)

    return agoda_comments


def extract_comments(prop_id, category, review_comments):
    comments = review_comments['comments']
    if len(comments) == 0:
        return None, None

    positive_comments = []
    negative_comments = []

    for comment in comments:
        c = re.sub(r'[\||\r\n|\n|\"]', ' ', comment['reviewComments'])

        rating = comment['rating']

        comment_resp = {
            "hotel_review_id": comment['hotelReviewId'],
            "property_id": prop_id,
            "category": category,
            "rating": rating,
            "review_comments": c,
            # "sentiment": sentiment,
        }

        if rating < 5:
            comment_resp['sentiment'] = 0
            negative_comments.append(comment_resp)
        elif rating >= 7:
            comment_resp['sentiment'] = 1
            positive_comments.append(comment_resp)

    return negative_comments, positive_comments


def extract_booking_comments(prop_id, category, review_comments):
    comments = review_comments['comments']
    if len(comments) == 0:
        return None, None

    positive_comments = []
    negative_comments = []

    for comment in comments:
        pc = re.sub(r'[\||\r\n|\n|\"]', ' ', comment['reviewPositives'])
        nc = re.sub(r'[\||\r\n|\n|\"]', ' ', comment['reviewNegatives'])

        rating = comment['rating']

        if pc is not None and pc:
            pos_comment_resp = {
                "hotel_review_id": comment['hotelReviewId'],
                "property_id": prop_id,
                "category": category,
                "rating": rating,
                "review_comments": pc,
                "sentiment": 1
            }
            positive_comments.append(pos_comment_resp)

        if nc is not None and nc:
            neg_comment_resp = {
                "hotel_review_id": comment['hotelReviewId'],
                "property_id": prop_id,
                "category": category,
                "rating": rating,
                "review_comments": nc,
                "sentiment": 0
            }
            negative_comments.append(neg_comment_resp)

    return negative_comments, positive_comments


def search_city(api, search_text, page_type_id):
    cities = api.search_city(search_text=search_text, page_type_id=page_type_id)

    jsonpath_expr = parse('$.ViewModelList[*]')

    city_ids = []

    for match in jsonpath_expr.find(cities):
        city_id = match.value['CityId']

        if city_id > 0 and city_id not in city_ids:
            city_ids.append(city_id)

    return city_ids


def search_city2(api, search_text, page_type_id):
    found_cities = api.search_city(search_text=search_text, page_type_id=page_type_id)
    jsonpath_expr = parse('$.ViewModelList[*]')

    cities = []

    for match in jsonpath_expr.find(found_cities):
        city_id = match.value['CityId']
        object_id = match.value['ObjectId']
        display_names = match.value['DisplayNames']
        category_name = None

        if display_names is not None:
            category_name = display_names['CategoryName']

        city = {
            "city_id": city_id,
            "object_id": object_id,
            "category_name": category_name
        }

        if city_id > 0 and city not in cities:
            cities.append(city)

    return cities


def search_hotels_by_city(api, city_ids):
    property_ids = {}

    for city_id in city_ids:
        hotels_in_city = api.search_hotel_by_city(city_id)
        jsonpath_expr = parse('$.data.citySearch.properties[*]')
        for match in jsonpath_expr.find(hotels_in_city):
            property_id = match.value['propertyId']

            if property_id > 0 and property_id not in property_ids:
                hotel = api.get_property(property_id)
                write_hotel('hotels_1.txt', property_id, hotel)
                property_ids[property_id] = str(hotel['openGraphs']['locality']).replace(" ", "_").lower()

    return property_ids


def search_hotels_by_category(api, cities, category_name):
    property_ids = {}

    for city in cities:

        hotels_in_city = None
        search_expr = None

        if category_name == 'City' and city['category_name'] == category_name:
            hotels_in_city = api.search_hotel_by_city(city['city_id'])
            search_expr = '$.data.citySearch.properties[*]'

        if category_name == 'Area' and city['category_name'] == category_name:
            hotels_in_city = api.search_hotel_by_area(city['city_id'], city['object_id'])
            search_expr = '$.data.areaSearch.properties[*]'

        if category_name == 'Landmark' and city['category_name'] == category_name:
            hotels_in_city = api.search_hotel_by_landmark(city['city_id'], city['object_id'])
            search_expr = '$.data.landmarkSearch.properties[*]'

        if hotels_in_city is None:
            continue

        jsonpath_expr = parse(search_expr)
        for match in jsonpath_expr.find(hotels_in_city):
            property_id = match.value['propertyId']

            if property_id > 0 and property_id not in property_ids:
                hotel = api.get_property(property_id)
                write_hotel('{0}_hotels_1.txt'.format(category_name), property_id, hotel)
                property_ids[property_id] = str(hotel['openGraphs']['locality']).replace(" ", "_").lower()

    return property_ids


def get_reviews(api, search_category, property_id, hotel_name, category):
    all_comments = []

    for num in range(10):
        review_comments = None

        if category == 'general':
            review_comments = api.get_hotel_reviews(property_id, num)

        if category == 'food':
            review_comments = api.get_food_review_comments(property_id, num)

        if category == 'housekeeping':
            review_comments = api.get_housekeeping_review_comments(property_id, num)

        if category == 'internet':
            review_comments = api.get_facility_review_comments(property_id, num)

        if review_comments is None:
            continue

        x = extract_all_comments(property_id, category, review_comments);

        if x is not None:
            all_comments.extend(x)


    if all_comments is not None:
        hotel_name = re.sub(r'[\W]', '_', hotel_name)
        write_sample("./02122025_worse_first/{0}_{1}_{2}_sample_data.txt".format(hotel_name, category, search_category),
                     all_comments)

        # negative_comments, positive_comments = extract_booking_comments(property_id, category, review_comments)
        #
        # if negative_comments is not None:
        #     hotel_name = re.sub(r'[\W]', '_', hotel_name)
        #     write_sample("{0}_{1}_{2}_negative_sample_data.txt".format(hotel_name, category, search_category),
        #                  negative_comments)
        #
        # if positive_comments is not None:
        #     hotel_name = re.sub(r'[\W]', '_', hotel_name)
        #     write_sample("{0}_{1}_{2}_positive_sample_data.txt".format(hotel_name, category, search_category),
        #                  positive_comments)


def main():
    api = AgodaAPI()
    # Chiangkhan, Chiang Mai, Krabi, Pattaya, Chanthaburi, Phuket, Phang Nga, Phetchabun, Khao Kho, Chiang Rai, Koh Samui, Koh Tao
    # Koh Samet, Koh Lipe, Phatthalung, Amphawa (Samut Songkhram), Khon Kaen, Chum Phae, Bueng Kan
    # Rayong, Koh Chang, Ranong, Suratthani, Bangkok, Saraburi, Ayutthaya, Kanchanaburi, Thong Pha Phum (Kanchanaburi)
    # Ratchaburi, Phetchaburi, Phetchaburi
    # page_type_id 13, 7

    search_cities = ['Chiangkhan', 'Chiang Mai', 'Krabi', 'Pattaya', 'Chanthaburi', 'Phuket', 'Phang Nga', 'Phetchabun',
                     'Khao Kho', 'Chiang Rai', 'Koh Samui', 'Koh Tao', 'Koh Samet', 'Koh Lipe', 'Phatthalung',
                     'Amphawa (Samut Songkhram)',
                     'Khon Kaen', 'Chum Phae', 'Bueng Kan', 'Rayong', 'Koh Chang', 'Ranong', 'Suratthani', 'Bangkok',
                     'Saraburi',
                     'Ayutthaya', 'Thong Pha Phum (Kanchanaburi)', 'Ratchaburi', 'Phetchaburi', 'Phetchaburi']

    search_76cities = ['Krabi', 'Bangkok', 'Kanchanaburi', 'Kalasin', 'KamphaengPhet', 'KhonKaen', 'Chanthaburi',
                       'Chachoengsao', 'ChonBuri', 'ChaiNat', 'Chaiyaphum', 'Chumphon', 'ChiangRai', 'ChiangMai',
                       'Trang', 'Trat', 'Tak', 'NakhonNayok', 'NakhonPathom', 'NakhonPhanom', 'NakhonRatchasima',
                       'NakhonSiThammarat', 'NakhonSawan', 'Nonthaburi', 'Narathiwat', 'Nan', 'BeungKan', 'BuriRam',
                       'PathumThani', 'PrachuapKhiriKhan', 'PrachinBuri', 'Pattani', 'PhraNakhonSiAyutthaya', 'Phayao',
                       'Phang-nga', 'Phatthalung', 'Phichit', 'Phitsanulok', 'Phetchaburi', 'Phetchabun', 'Phrae',
                       'Phuket',
                       'MahaSarakham', 'Mukdahan', 'MaeHongSon', 'Yasothon', 'Yala', 'RoiEt', 'Ranong', 'Rayong',
                       'Ratchaburi',
                       'LopBuri', 'Lampang', 'Lamphun', 'Loei', 'SiSaKet', 'SakonNakhon', 'Songkhla', 'Satun',
                       'SamutPrakan',
                       'SamutSongkhram', 'SamutSakhon', 'SaKaeo', 'Saraburi', 'SingBuri', 'Sukhothai', 'SuphanBuri',
                       'SuratThani', 'Surin', 'NongKhai', 'NongBuaLamPhu', 'AngThong', 'AmnatCharoen', 'UdonThani',
                       'Uttaradit', 'UthaiThani', 'UbonRatchathani']

    search_76cities2 = ['LopBuri', 'Lampang', 'Lamphun', 'Loei', 'SiSaKet', 'SakonNakhon', 'Songkhla', 'Satun',
                        'SamutPrakan',
                        'SamutSongkhram', 'SamutSakhon', 'SaKaeo', 'Saraburi', 'SingBuri', 'Sukhothai', 'SuphanBuri',
                        'SuratThani', 'Surin', 'NongKhai', 'NongBuaLamPhu', 'AngThong', 'AmnatCharoen', 'UdonThani',
                        'Uttaradit', 'UthaiThani', 'UbonRatchathani']

    cities1 = ['Bangkok', 'Nonthaburi', 'Pak Kret', 'Hat Yai', 'Chiang Mai', 'Nakhon Ratchasima', 'Surat Thani',
               'Udon Thani',
               'Ban Bang Pu Mai', 'Phatthaya', 'Khon Kaen', 'Ban Mangkon', 'Nakhon Si Thammarat', 'Nakhon Sawan',
               'Phuket',
               'Ban Talat Rangsit', 'Nakhon Pathom', 'Ubon Ratchathani', 'Phitsanulok', 'Chiang Rai', 'Ban Suan',
               'Samut Sakhon',
               'Songkhla', 'Ban Rangsit', 'Saraburi', 'Rayong', 'Yala', 'Trang', 'Ban Bang Kaeo', 'Samut Prakan',
               'Phra Nakhon Si Ayutthaya', 'Lampang', 'Muban Saeng Bua Thong', 'Prachuap Khiri Khan', 'Sakon Nakhon',
               'Maha Sarakham', 'Bang Bua Thong', 'Nong Khai', 'Bang Kruai', 'Pattani', 'Ban Sai Ma Tai', 'Si Sa Ket',
               'Narathiwat', 'Ban Na Pa', 'Chachoengsao', 'Samrong', 'Surin', 'Chaiyaphum', 'Ratchaburi', 'Roi Et']
    cities2 = ['Phatthalung', 'Ban Bang Krang', 'Ban Ang Sila', 'Kalasin', 'Uttaradit', 'Chumphon', 'Mukdahan',
               'Ban Bang Khu Wat', 'Chon Buri', 'Krabi', 'Sai Mai', 'Kamphaeng Phet', 'Samut Songkhram', 'Buri Ram',
               'Kathu',
               'Ban Bang Phun', 'Nakhon Phanom', 'Suphan Buri', 'Bang Sao Thong', 'Krathum Baen', 'Amnat Charoen',
               'Kanchanaburi',
               'Lop Buri', 'Chanthaburi', 'Satun', 'Phetchaburi', 'Phra Pradaeng', 'Phichit', 'Loei', 'Phetchabun',
               'Nong Bua Lamphu', 'Nan', 'Yasothon', 'Ban Rawai', 'Prachin Buri', 'Sing Buri', 'Sa Kaeo',
               'Pathum Thani', 'Tak',
               'Phayao', 'Phrae', 'Ranong', 'Nakhon Nayok', 'Sukhothai', 'Uthai Thani', 'Phra Samut Chedi',
               'Ban Bang Sai',
               'Ang Thong', 'Lamphun', 'Chai Nat']
    cities3 = ['Trat', 'Phangnga', 'Mae Hong Son', 'Bueng Kan', 'Ko Samui', 'Hua Hin', 'Khlong Luang',
               'Ban Plai Bua Phatthana',
               'Ban Bang Mae Nang', 'Ban Pet', 'Singhanakhon', 'Ban Wat Lak Hok', 'Su-ngai Kolok', 'Ban Bang Khu Lat',
               'Ban Mueang Na Tai', 'Pak Chong', 'Cha-am', 'Phra Phutthabat', 'Ban Pak Phun', 'Chum Phae', 'Mae Sot',
               'Thung Song', 'Ban Phai', 'Tha Yang', 'Warin Chamrap', 'Ban Chang', 'Ban Phonla Krang', 'Betong',
               'Takhli',
               'Sattahip', 'Ban Phru', 'Si Racha', 'Ban Bang Rin', 'Wichian Buri', 'Ban Piang Luang', 'Nang Rong',
               'Wang Nam Yen',
               'Sadao', 'Mae Sai', 'Na Klang', 'Ban Tha Pha', 'Pak Phanang', 'Ban Tha Kham', 'Ban Na San', 'Ban Bueng',
               'Kantharalak', 'Ban Mae Hia Nai', 'Tak Bai']
    cities4 = ['Ban Na Yang', 'Ban Mai', 'Sam Phran', 'Tha Bo', 'Sikhio', 'San Kamphaeng', 'Klaeng', 'Ban Thum',
               'Ban Phe',
               'Ban Pong', 'Lam Luk Ka', 'Ban Song', 'Rattaphum', 'Sawankhalok', 'Ban Cho Ho', 'Pran Buri',
               'Ban Thung Tam Sao',
               'Ban Lam Narai', 'Chai Prakan', 'Bang Phae', 'Aranyaprathet', 'Ban Dung', 'Si Satchanalai',
               'Ban Na Kham',
               'Khao Yoi', 'Ban Duea', 'Ban Bang Muang', 'Thoen', 'Ban Kaeng', 'Sai Buri', 'Det Udom', 'Pak Thong Chai',
               'Bua Yai', 'Bang Racham', 'Taphan Hin', 'Ban Tha Luang Lang', 'Ban Mae Kaluang', 'Ban Bung Kha',
               'Dok Kham Tai',
               'Ban Chorakhe Samphan', 'Ban Bang Lamung', 'Song Phi Nong', 'Ban Tat', 'Chaiyo', 'Ban Laem',
               'Kaeng Khoi',
               'Nong Khae']
    cities5 = ['Ban Muang Ngam', 'Ban Bang Non', 'Chok Chai', 'Ban Tom Klang', 'Kantang', 'Rong Kwang', 'Ban Bang Yai',
               'Huai Yot', 'Na Wa', 'Ban Bo Luang', 'Wang Saphung', 'Don Sak', 'Nong Bua', 'Ban Phan Don', 'Kuchinarai',
               'Ban Wiang Phan', 'Phon', 'Lom Sak', 'Ban Bang Toei', 'Den Chai', 'Phanat Nikhom', 'Satuek', 'Salaya',
               'Lang Suan',
               'Bang Ban', 'Kaset Wisai', 'Si Wilai', 'Ban Bo Phlap', 'Tha Chang', 'Fao Rai', 'Ban Yang Hom',
               'Phibun Mangsahan',
               'Phrai Bueng', 'Khlung', 'Pua', 'Sam Ko', 'Wang Sombun', 'Ban Ko', 'Ban Lueak', 'Ban Bang Phlap',
               'Ban Thung Khao Phuang', 'Prakhon Chai', 'Phai Sali', 'Phon Charoen', 'Tha Muang', 'Ban Klang']
    cities6 = ['Kut Chap', 'Kranuan', 'Ban Bong Tai', 'Nong Ki', 'Phak Hai', 'Sung Noen', 'Ban Bu Sung', 'Kamalasai',
               'Tha Mai',
               'Mae Ai', 'Non Sung', 'Nong Wua So', 'Bueng Khong Long', 'Photharam', 'Chom Thong', 'Chiang Klang',
               'Ban Krot',
               'Thap Khlo', 'Wiang Sa', 'Mae Rim', 'Kanchanadit', 'Bang Khla', 'Ban Tha Phra', 'Nakhon Thai',
               'Nong Kung Si',
               'Suwannaphum', 'Pong Nam Ron', 'Kaeng Khro', 'Thung Sai', 'Kosum Phisai', 'Akat Amnuai', 'Tha Luang',
               'Pa Mok',
               'Thap Than', 'Kui Buri', 'Takua Pa', 'Ban Na', 'Pa Sang', 'Phimai', 'Ban Ratchakrut', 'Yang Talat',
               'Nam Som',
               'Nakhon Chai Si', 'Bang Len', 'Sawang Daen Din']
    cities7 = ['Na Yung', 'Bang Mun Nak', 'Non Sang', 'Kumphawapi', 'Tha Maka', 'U Thong', 'Phayakkhaphum Phisai',
               'Khanu Woralaksaburi', 'Chaiwan', 'Ban Buak Khang', 'Chonnabot', 'Ron Phibun', 'Sawang Wirawong',
               'Dong Luang',
               'Chumsaeng', 'Damnoen Saduak', 'Thung Saliam', 'Khon Buri', 'Soeng Sang', 'Ban Phue', 'Chaiya',
               'Bang Pa-in',
               'Ban Duea', 'Hang Dong', 'Uthumphon Phisai', 'Nong Phai', 'Phu Kradueng', 'Ra-ngae', 'Tha Ruea',
               'Sa Bot',
               'Na Chaluai', 'Thung Fon', 'Si Chiang Mai', 'Nakhon Luang', 'Bamnet Narong', 'Bo Phloi', 'Ko Pha-Ngan',
               'Ban Chan',
               'Charoen Sin', 'Ban Haet', 'Ban Bang Pakong', 'Chiang Kham', 'Phan Thong', 'Na Duang']
    cities8 = ['Phanom Sarakham', 'Yaring', 'That Phanom', 'Nong Chik', 'Ban Hua Saphan', 'Ban Tak', 'Lat Yao',
               'Phu Khiao',
               'Pa Daet', 'Dan Khun Thot', 'Bua Chet', 'Wiset Chaichan', 'Nikhom Kham Soi', 'Si Prachan', 'Phop Phra',
               'Sai Mun',
               'Prathai', 'Nong Song Hong', 'Rong Kham', 'Phanna Nikhom', 'Khok Samrong', 'Lom Kao', 'Pueai Noi',
               'Wanon Niwat',
               'Ban Chet Samian', 'Kao Liao', 'Borabue', 'Huai Mek', 'Moeiwadi', 'Phachi', 'Non Sila', 'Phayuha Khiri',
               'Ban Bang Tabun', 'Ao Luek', 'Ku Kaeo', 'Ban Hat Lek', 'Pong', 'Ban Krang', 'Bang Sai', 'Kae Dam',
               'Kham Sakae Saeng', 'Phanom Thuan']
    cities9 = ['Ko Chang', 'Sam Sung', 'Yarang', 'Tha Wang Pha', 'Waeng Yai', 'Nong Muang', 'Nong Na Kham', 'Sanom',
               'In Buri',
               'Mae Chai', 'Kut Bak', 'Si Sakhon', 'Phanom', 'Thung Yai', 'Ban Kham Pom', 'Ban Nong Samet',
               'Ban Pa Lu Ru',
               'Ban Don Sai', 'Ban Tham', 'Ban Huai Mai', 'Ban Banlang', 'Ban Pao', 'Ban Patan Mai', 'Ban Bua Ngam',
               'Sichon',
               'Ban Karaket', 'Ban Kamphuan', 'Ban Wang Kalang', 'Ban Phon Yai', 'Ban Tai', 'Ban Ta Hua Fai',
               'Ban Dong Mafai',
               'Ban Chiang', 'Ban Talat Ko Ta Ba Ru', 'Ban Chiang Klom', 'Ban Nam Phong', 'Ban Bang Pramung', 'Ban San']

    page_type_ids = [1, 7, 13]

    # language = [1] english
    # language = [22] thai

    operations = ['Area', 'City', 'Landmark']

    operations1 = ['Area']

    operations2 = ['City']

    operations3 = ['Landmark']

    for c in cities9:
        for p in page_type_ids:
            cities = search_city2(api, c, p)

            for o in operations:

                if o == 'Area':
                    continue
                elif o == 'City':
                   hotels = search_hotels_by_city(api, cities)


                # hotels = search_hotels_by_category(api, cities, o)
                write_hotel(f'./${c}_{p}_{o}.txt', hotels, o)

                # categories = ['general']
                #
                # for property_id, hotel_name in hotels.items():
                #     for category in categories:
                #         get_reviews(api, o, property_id, hotel_name, category)

    # with open('./th_hotels.json') as file:
    #     hotels = json.load(file)
    #
    #     categories = ['general']
    #     for o in operations:
    #         for h in hotels:
    #             for category in categories:
    #                 get_reviews(api, o, h['property_id'], h['hotel_name'], category)


if __name__ == "__main__":
    main()
