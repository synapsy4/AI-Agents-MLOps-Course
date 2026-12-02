import json
import requests
import random
import os

DATASET_PATH = os.path.expanduser("data/News_Category_Dataset_v3.json")
API_URL = "http://news-classifier-api:8080/evaluate"
SAMPLE_SIZE = 250

def load_and_sample_dataset(file_path, sample_size):
    articles = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                data = json.loads(line.strip())
                articles.append({
                    "text": data.get("headline", ""),
                    "true_label": data.get("category", "").upper()
                })
            except json.JSONDecodeError as e:
                print(f"Warning: skipped a malformed JSON line: {e}")
                continue
    
    if len(articles) > sample_size:
        return random.sample(articles, sample_size)
    return articles

if __name__ == "__main__":
    print(f"Loading and sampling the dataset from: {DATASET_PATH}...")
    evaluation_data = load_and_sample_dataset(DATASET_PATH, SAMPLE_SIZE)

    if not evaluation_data:
        print("No data could be loaded for the evaluation. Check the dataset path and its contents.")
    else:
        print(f"Sending {len(evaluation_data)} articles to the API for evaluation ({API_URL})...")
        try:
            response = requests.post(API_URL, json=evaluation_data, timeout=300)
            response.raise_for_status()
            result = response.json()
            print("Evaluation succeeded!")
            print(f"Accuracy: {result.get('accuracy', 'N/A'):.4f}")
            print(f"Number of evaluated items: {result.get('evaluated_items', 'N/A')}")
        except requests.exceptions.RequestException as e:
            print(f"Error while sending the evaluation request: {e}")
        except json.JSONDecodeError:
            print(f"Error while decoding the JSON response from the API: {response.text}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
