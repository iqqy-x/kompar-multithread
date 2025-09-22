import requests
import pandas as pd
import threading
import time
from tqdm import tqdm
import os
from dotenv import load_dotenv  

load_dotenv()
API_KEY = os.getenv("API_KEY")

URL = "http://api.weatherapi.com/v1/current.json"

class WeatherThread(threading.Thread):
    def __init__(self, row, results, index, pbar):
        threading.Thread.__init__(self)
        self.row = row
        self.results = results
        self.index = index
        self.pbar = pbar

    def run(self):
        kabupaten = self.row["nama_kota"]
        kecamatan = self.row["nama_kecamatan"]
        lat = self.row["latitude"]
        lon = self.row["longitude"]

        try:
            params = {"key": API_KEY, "q": f"{lat},{lon}", "aqi": "no"}
            r = requests.get(URL, params=params, timeout=10)
            js = r.json()

            if "current" in js:
                c = js["current"]
                self.results[self.index] = [
                    kabupaten, kecamatan, lat, lon,
                    c["last_updated"], c["temp_c"], c["humidity"], c["condition"]["text"],
                    c["wind_kph"]/3.6, c["wind_degree"], c["uv"]
                ]
                print(f"[Thread-{self.index}] {kabupaten} - {kecamatan} → {c['temp_c']}°C, {c['condition']['text']}")
            else:
                self.results[self.index] = [kabupaten, kecamatan, lat, lon, "No Data", None, None, None, None, None, None]
                print(f"[Thread-{self.index}] {kabupaten} - {kecamatan} → No Data")

        except Exception as e:
            self.results[self.index] = [kabupaten, kecamatan, lat, lon, f"Error: {str(e)}", None, None, None, None, None, None]
            print(f"[Thread-{self.index}] {kabupaten} - {kecamatan} → Error: {e}")

        finally:
            self.pbar.update(1)  

def main():
    start_time = time.time()

    df = pd.read_csv("jabarclean.csv")  
    df_sample = df   

    results = [None] * len(df_sample)
    threads = []

    with tqdm(total=len(df_sample), desc="Mengambil data cuaca", ncols=100) as pbar:
        for i, row in df_sample.iterrows():
            t = WeatherThread(row, results, i, pbar)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

    columns = ["Kabupaten/Kota", "Kecamatan", "Latitude", "Longitude", "Last Update",
               "Suhu (°C)", "Kelembapan (%)", "Kondisi Cuaca",
               "Kecepatan Angin (m/s)", "Arah Angin (°)", "UV Index"]

    df_out = pd.DataFrame(results, columns=columns)
    df_out.to_excel("jabar_sore.xlsx", index=False)

    elapsed_time = time.time() - start_time
    menit, detik = divmod(int(elapsed_time), 60)

    print(f"\nHasil disimpan di jabar_sore.xlsx")
    print(f"Total waktu eksekusi: {menit} menit {detik} detik")

if __name__ == "__main__":
    main()
