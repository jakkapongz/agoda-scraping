import requests
import json


class AgodaAPI:

    def __init__(self):
        self.default_headers = {'content-type': 'application/json; charset=UTF-8',
                                'accept': 'application/json',
                                'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.83 Safari/537.36'}

    def search_city(self, search_text, origin='TH',page_type_id=103, is_hotel_land_search=True):
        url = 'https://www.agoda.com/api/cronos/search/GetUnifiedSuggestResult/3/1/1/0/en-us/'
        params = {
            "searchText": search_text,
            "origin": origin,
            "pageTypeId": page_type_id,
            "isHotelLandSearch": is_hotel_land_search
        }

        response = requests.get(url, params,
                                headers=self.default_headers)

        if response.status_code == requests.codes.ok:
            return response.json()

        return None

    def search_hotel_by_city(self, city_id):

        with open('./search_hotel_by_city_request.json') as file:
            request_body = json.load(file)

        request_body['variables']['CitySearchRequest']['cityId'] = city_id
        request_body['variables']['ContentSummaryRequest']['context']['searchCriteria']['cityId'] = city_id

        url = 'https://www.agoda.com/graphql/search'

        self.default_headers['ag-language-locale'] = 'en-us'

        response = requests.post(url=url, headers=self.default_headers,
                                 data=json.dumps(request_body))

        if response.status_code == requests.codes.ok:
            return response.json()

        return None

    def search_hotel_by_area(self, city_id, area_id):

        with open('./search_hotel_by_area_request.json') as file:
            request_body = json.load(file)

        request_body['variables']['AreaSearchRequest']['cityId'] = city_id
        request_body['variables']['AreaSearchRequest']['areaId'] = area_id
        request_body['variables']['ContentSummaryRequest']['context']['searchCriteria']['cityId'] = city_id

        url = 'https://www.agoda.com/graphql/search'

        self.default_headers['ag-language-locale'] = 'en-us'

        response = requests.post(url=url, headers=self.default_headers,
                                 data=json.dumps(request_body))

        if response.status_code == requests.codes.ok:
            return response.json()

        return None

    def search_hotel_by_landmark(self, city_id, landmark_id):

        with open('./search_hotel_by_landmark_request.json') as file:
            request_body = json.load(file)

        request_body['variables']['LandmarkSearchRequest']['landmarkId'] = landmark_id
        request_body['variables']['ContentSummaryRequest']['context']['searchCriteria']['cityId'] = city_id

        url = 'https://www.agoda.com/graphql/search'

        self.default_headers['ag-language-locale'] = 'en-us'

        response = requests.post(url=url, headers=self.default_headers,
                                 data=json.dumps(request_body))

        if response.status_code == requests.codes.ok:
            return response.json()

        return None

    def get_property(self, object_id):

        url = 'https://www.agoda.com/api/cronos/seo/property'

        property_request_body = {
            "objectId": object_id
        }

        response = requests.post(url=url, headers=self.default_headers,
                                 data=json.dumps(property_request_body))

        if response.status_code == requests.codes.ok:
            return response.json()

        return None

    def get_hotel_reviews(self, hotel_id, hotel_provider_id,
                          review_provider_ids=[332, 3038, 27901, 28999, 29100, 27999, 27980, 27989, 29014],
                          demo_graphic_id=0, is_review_page=False, is_crawlable_page=True, pagination_size=5,
                          sorting=3, page_no=1, page_size=100):
        return self.get_review_comments(hotel_id=hotel_id,
                                        search_filter=[
                                            {
                                                "id": 0,
                                                "value": [
                                                    "0"
                                                ]
                                            }
                                        ],
                                        page_no=page_no,
                                        sorting=sorting)

    def get_food_review_comments(self, hotel_id, page_no=1, sorting=2):
        return self.get_review_comments(hotel_id=hotel_id,
                                        search_filter=[
                                            # {
                                            #     "id": 0,
                                            #     "value": [
                                            #         "0"
                                            #     ]
                                            # },
                                            {
                                                "id": 7,
                                                "value": [
                                                    "1"
                                                ]
                                            },
                                            {
                                                "id": 7,
                                                "value": [
                                                    "2"
                                                ]
                                            },
                                            # {
                                            #     "id": 6,
                                            #     "value": [
                                            #         "180209"
                                            #     ]
                                            # },
                                            # {
                                            #     "id": 6,
                                            #     "value": [
                                            #         "186217"
                                            #     ]
                                            # }
                                        ],
                                        page_no=page_no,
                                        sorting=sorting)

    def get_swimming_pool_review_comments(self, hotel_id, page_no=1, sorting=2):
        return self.get_review_comments(hotel_id=hotel_id,
                                        search_filter=[
                                            {
                                                "id": 7,
                                                "value": [
                                                    "4"
                                                ]
                                            },
                                            {
                                                "id": 6,
                                                "value": [
                                                    "213"
                                                ]
                                            },
                                            {
                                                "id": 6,
                                                "value": [
                                                    "7246"
                                                ]
                                            }
                                        ],
                                        page_no=page_no,
                                        sorting=sorting)

    def get_facility_review_comments(self, hotel_id, page_no=1, sorting=2):
        return self.get_review_comments(hotel_id=hotel_id,
                                        search_filter=[
                                            {
                                                "id": 7,
                                                "value": [
                                                    "8"
                                                ]
                                            },
                                            # {
                                            #     "id": 6,
                                            #     "value": [
                                            #         "213"
                                            #     ]
                                            # }
                                        ],
                                        page_no=page_no,
                                        sorting=sorting)

    def get_housekeeping_review_comments(self, hotel_id, page_no=1, sorting=2):
        return self.get_review_comments(hotel_id=hotel_id,
                                        search_filter=[
                                            {
                                                "id": 7,
                                                "value": [
                                                    "25"
                                                ]
                                            }
                                        ],
                                        page_no=page_no,
                                        sorting=sorting)

    def get_beach_review_comments(self, hotel_id, page_no=1, sorting=2):
        return self.get_review_comments(hotel_id=hotel_id,
                                        search_filter=[
                                            {
                                                "id": 7,
                                                "value": [
                                                    "7"
                                                ]
                                            }
                                        ],
                                        page_no=page_no,
                                        sorting=sorting)

    def get_review_comments(self, hotel_id, provider_ids=[332, 3038, 27901, 28999, 29100, 27999, 27980, 27989, 29014],
                            search_filter=[],
                            review_provider_ids=[332, 3038, 27901, 28999, 29100, 27999, 27980, 27989, 29014],
                            demo_graphic_id=0, is_review_page=False, is_crawlable_page=True, pagination_size=70,
                            sorting=7, page_no=1, page_size=100):

        with open('./review_comments_request.json') as file:
            request_body = json.load(file)

        request_body['hotelId'] = hotel_id
        request_body['searchFilters'] = search_filter
        request_body['providerIds'] = provider_ids
        request_body['page'] = page_no
        request_body['sorting'] = sorting

        url = 'https://www.agoda.com/api/cronos/property/review/ReviewComments'

        response = requests.post(url=url, headers=self.default_headers,
                                 data=json.dumps(request_body))

        if response.status_code == requests.codes.ok:
            return response.json()

        return None
