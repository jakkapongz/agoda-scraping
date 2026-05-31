import pickle
import pandas as pd
import os.path


def main():
    hotels = pd.read_pickle('./data/en_hotels1.pickle')

    print(type(hotels))


if __name__ == "__main__":
    main()
