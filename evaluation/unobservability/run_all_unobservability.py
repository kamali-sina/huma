from feature_extractor import FeatureExtractor
from two_sample_KS_test import get_two_sample_KS_value
from predictor import predict_wrapper

countries = ['us', 'india', 'germany']

for country in countries:
    print(f'_______========Results for the {country.upper()} server========_______')

    get_two_sample_KS_value(country)

    extractor = FeatureExtractor(f"results_{country}_obs/", name=f"run_{country}")
    extractor.extract()

    predict_wrapper(country)
    
