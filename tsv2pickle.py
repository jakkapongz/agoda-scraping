import pickle
import pandas as pd
import os.path


def read_tsv_data(file_path):
    if not os.path.exists(file_path):
        raise Exception("File not found!")

    data = pd.read_csv(file_path, sep='\t')

    return data


def write_pickle_data(file_path, data):
    with open(file_path, 'wb') as handle:
        pickle.dump(data, handle, protocol=pickle.HIGHEST_PROTOCOL)


def main():
    tsv_data = read_tsv_data("/Volumes/Macintosh HD/PyCharm/agoda-scraping/data/sample_07102022_1"
                             "/good_th_comments_5000.tsv")

    reviews_df = pd.DataFrame(tsv_data, columns=['review_id', 'hotel_name', 'rating', 'label', 'review_text'])

    reviews = []

    for idx, row in reviews_df.iterrows():
        data = {
            "review_id": row['review_id'],
            "hotel_name": row['hotel_name'],
            "rating": row['rating'],
            "label": row['label'],
            "review_text": str(row['review_text']).encode('utf-8')
        }
        # unicode(comment['review_comments']).encode("utf-8")
        # print("index: {0}, review_id: {1}, hotel_name: {2}, review_text: {3}".format(idx,
        #                                                                              row['review_id'],
        #                                                                              row['hotel_name'],
        #                                                                              row['review_text']))
        reviews.append(data)
    #
    write_pickle_data('./data/good_th_comments_5000.pkl', reviews)
    #
    with open('./data/good_th_comments_5000.pkl', mode='rb') as f:
        loaded_obj = pickle.load(f)

    print(len(loaded_obj))
    # unicode(comment['review_comments']).encode("utf-8")
    print(str(loaded_obj[4999]['review_text']))

    # print("index: {0}, review_id: {1}, hotel_name: {2}, review_text: {3}".format(idx,
    #                                                                              row['review_id'],
    #                                                                              row['hotel_name'],
    #                                                                              row['review_text']


if __name__ == "__main__":
    main()
