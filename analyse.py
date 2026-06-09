import pandas as pd
import matplotlib.pyplot as plt

def load_data(csv_path: str) -> pd.DataFrame:
    print(f"Viewing path {csv_path}")
    df = pd.read_csv(csv_path)
    print(f" Total columns: {len(df.columns)}")
    print(f" Total rows: {len(df)}")
    return df

def normalize_queries(df: pd.DataFrame) -> pd.DataFrame:
    to_replace = [
        'vk', 'vkontakte.ru', 'vkontakte', 'v kontakte', 'vkontаkte.ru',
        'вк', 'вконтакте.ру', 'вконтакте', 'в контакте'
    ]
    df['query'] = df['query'].replace(to_replace,value='вконтакте')
    to_replace = [
        'однокласники', 'одноклассники.ru', 'odnoklassniki.ru'
    ]
    df['query'] = df['query'].replace(to_replace,value='одноклассники')
    df = df.groupby(['year', 'query'])['score'].max().reset_index()
    return df

def plot_top_queries(df: pd.DataFrame, top_n: int = 20):
    top_queries = df.groupby('query')['score'].sum().nlargest(top_n).index
    filtered = df[df['query'].isin(top_queries)]
    pivot = filtered.pivot_table(index='year', columns='query', values='score', fill_value=0)

    plt.rcParams['font.family'] = 'monospace'
    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor("#2BA5BB")
    im = ax.imshow(pivot.values, aspect='auto', cmap='Blues') # score
    ax.set_xticks(range(len(pivot.columns)), labels=pivot.columns,
              rotation=25, ha="right", rotation_mode="anchor") # queries
    ax.set_yticks(range(len(pivot.index)), labels=pivot.index) # years

    for i in range(len(pivot.index)): # years
        for j in range(len(pivot.columns)): # queries
            value = int(pivot.values[i, j])
            text = ax.text(j, i, str(value), ha="center", va="center", color="k")

    ax.set_title(f"Top {top_n} Google queries in Poland by year") #TODO: unhardcode country name
    fig.tight_layout()
    plt.savefig("output/chart", dpi=150, bbox_inches='tight')
    print("Saved: output/chart")
    plt.show()

if __name__ == "__main__":
    csv_path = "output/PL_2005-2026.csv" #TODO: unhardcode csv_path
    df = load_data(csv_path)
    df = normalize_queries(df)
    plot_top_queries(df)

# Find top 10-20 queries by all time
# Then display it like this

#      | 'vk' | 'instagram' | 'погодa'  
# 2005 | 100  | 0           |  20 
# 2006 | 70   | 0           |  40
# .... | ..   | ..          |  ..
# 2026 | 0    | 50          |  60