import requests
import pandas as pd 
import matplotlib.pyplot as plt 
from pathlib import Path 
BASE_DIR=Path(__file__).resolve().parent.parent
OUTPUT_DIR=BASE_DIR/"outputs"
API_URL="https://datasets-server.huggingface.co/rows"
def fetch_scores():
    params={
        "dataset":"mstz/student_performance",
        "config":"math",
        "split":"train",
        "offset":0,
        "length":10
    }
    response=requests.get(
        API_URL,params=params,timeout=60
    )
    response.raise_for_status()
    data=response.json()
    students=[]
    for index,item in enumerate(data.get("rows",[]),1):
        score=item["row"].get("reading_score")
        if isinstance(score,(int,float)) and 0 <=score<=100:
            students.append({
                "Student":f"Student{index}",
                "Score":score
            })
    return students
def process_scores(students):
    df=pd.DataFrame(students)
    average=df["Score"].mean()
    print("\nStudent Test Scores")
    print("-" * 40)
    print(df.to_string(index=False))
    print("\nTotal Students:",len(df))
    print(f"Average score:{average:.2f}")
    return df,average
def create_chart(df,average):
    OUTPUT_DIR.mkdir(parents=True,exist_ok=True)
    plt.figure(figsize=(12,6))
    bars=plt.bar(
        df["Student"],
        df["Score"],
        color="steelblue"
    )
    plt.axhline(
        y=average,
        color="red",
        linestyle="--",
        label=f"Average:{average:.2f}"
    )
    plt.bar_label(bars)
    plt.title("Student Reading Test Scores")
    plt.xlabel("Students")
    plt.ylabel("Score out of 100")
    plt.ylim(0,110)
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    chart_path=OUTPUT_DIR/"student_scores_chart.png"
    plt.savefig(chart_path,dpi=300)
    print("\nChart saved at:",chart_path)
    plt.show()
    plt.close()
def main():
    try:
        print("Fetching student scores from API....")
        students=fetch_scores()
        if not students:
            print("NO valid student scores found.")
            return
        df,average=process_scores(students)
        create_chart(df,average)
    except requests.exceptions.RequestException as error:
        print("API error:",error)
    except(ValueError,KeyError) as error:
        print("Data processing erorr:",error)
if __name__=="__main__":
    main()





