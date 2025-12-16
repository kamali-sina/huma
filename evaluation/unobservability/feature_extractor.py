import os
from tqdm import tqdm
import pandas as pd
from modified_features import extract_features
import shutil
from settings import SCRAPE_OUTPUT_DIRECTORY

RESULT_DIR = "featuresData/"
TRACE_FILE_BASENAME = "fp2MBtest"
FEATURES_FILENAME = "features.csv"
LABELS_FILENAME = "labels.csv"
ID_DICT_FILENAME = "id_dict.csv"


class FeatureExtractor:
    def __init__(
        self,
        traces_dir: str,
        minimum_run_id=0,
        skip_run_ids=[],
        name="default",
        trace_line_limit=None,
        save_path=None,
    ) -> None:
        self.traces_dir = traces_dir
        self.minimum_run_id = minimum_run_id
        self.skip_run_ids = skip_run_ids
        self._id_counter = -1
        self.trace_line_limit = trace_line_limit
        self._id_dict = {}
        self.name = name
        self._create_if_not_exists(os.path.join(SCRAPE_OUTPUT_DIRECTORY))
        self._create_if_not_exists(os.path.join(SCRAPE_OUTPUT_DIRECTORY, RESULT_DIR))
        if not save_path:
            self.target_dir = os.path.join(
                SCRAPE_OUTPUT_DIRECTORY, RESULT_DIR, f"{name}/"
            )
        else:
            self.target_dir = save_path
        self._create_fresh_dir(self.target_dir)

    def _get_next_id(self):
        self._id_counter += 1
        return self._id_counter

    def extract(self) -> None:
        run_list = [
            f
            for f in os.listdir(self.traces_dir)
            if f.find("_") != -1 and f.find("DS_Store") == -1
        ]
        print(f"Found {len(run_list)} raw trace runs.")

        counter = {}
        features = []
        labels = []
        print("Extracting features...")

        for run in tqdm(run_list):
            file_list = [
                f
                for f in os.listdir(os.path.join(self.traces_dir, run))
                if f.find(".csv") != -1
            ]
            for file in file_list:
                file_features, requester_id = self._file_to_features(
                    os.path.join(self.traces_dir, run, file)
                )

                features.append(file_features)
                labels.append(requester_id)
                counter[requester_id] = counter.get(requester_id, 0) + 1

        self._save_features(features, labels, self.target_dir)

    def _save_features(self, features, labels, savepath):
        with open(os.path.join(savepath, FEATURES_FILENAME), "w") as file:
            # with open(TAGS_FILENAME, 'r') as tags_file:
            #     file.write(tags_file.read())
            for line in features:
                str_line = list(map(str, line))
                file.write(",".join(str_line) + "\n")

        with open(os.path.join(savepath, LABELS_FILENAME), "w") as file:
            for label in labels:
                file.write(str(label) + "\n")

        with open(os.path.join(savepath, ID_DICT_FILENAME), "w") as file:
            file.write("name,id\n")
            for key in self._id_dict.keys():
                file.write("%s,%s\n" % (key, self._id_dict[key]))

    def _create_fresh_dir(self, path):
        if not os.path.exists(path):
            os.mkdir(path)
        else:
            shutil.rmtree(path)
            os.mkdir(path)

    def _create_if_not_exists(self, path):
        if not os.path.exists(path):
            os.mkdir(path)

    def _file_to_features(self, filepath):
        filename = os.path.basename(filepath)
        df = pd.read_csv(filepath)
        if self.trace_line_limit and df.shape[0] > self.trace_line_limit:
            df = df.head(self.trace_line_limit)
        features = self._extract_features_from_df(df)
        if "benign" in filename:
            requester_id = 0
        elif "huma" in filename:
            requester_id = 1
        else:
            print(f"what the hell is this? {filename}")
        return features, requester_id

    def _extract_features_from_df(self, df: pd.DataFrame) -> list:
        times = df["time"]
        sizes = df["size"]
        list_data = list(zip(times, sizes))

        return extract_features(list_data)


if __name__ == "__main__":
    # TODO: Fix foldername
    extractor = FeatureExtractor("results/", name="run_fak")
    extractor.extract()

    # extractor = FeatureExtractor("results/benign_run_0", name='benign_run_0')
    # extractor.extract()
