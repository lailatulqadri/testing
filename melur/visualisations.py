import plotly.express as px


def ranking(table, limit):
    data = table.head(limit).iloc[::-1]
    fig = px.bar(data, x="frequency", y="term", orientation="h",
                 labels={"term": "", "frequency": "Kekerapan"},
                 color_discrete_sequence=["#007565"], text_auto=True)
    fig.update_yaxes(type="category", automargin=True)
    return fig.update_layout(height=max(300, len(data)*32+85), margin=dict(t=12,b=35))


def distribution(values, label):
    return px.histogram(x=values, labels={"x": label}, color_discrete_sequence=["#5264AA"]
                        ).update_layout(yaxis_title="Bilangan", height=300, margin=dict(t=15))
