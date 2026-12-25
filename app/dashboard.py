# load pandas for tables
import pandas as pd
# load plotly for the charts
import plotly.express as px
# load streamlit for the web page
import streamlit as st

# name the browser tab and use the full screen width
st.set_page_config(page_title="Healthcare breach dashboard", layout = "wide")
# big title at the top
st.title("Who gets hit, how, and how bad is it? US healthcare data breaches")
# small gray note which goes under the title
st.caption("Source: HHS Office for Civil Rights breach list (500+ people affected), "
           "via the datahub.io mirror. Years are the year a breach was REPORTED.")

# load the per year data
by_year = pd.read_csv("data/dashboard/by_year_type.csv")
# load who reports data
entity = pd.read_csv("data/dashboard/by_entity.csv")
# load where the hacked data was
location = pd.read_csv("data/dashboard/hacking_location.csv")
# load the 10 biggest breaches
top10 = pd.read_csv("data/dashboard/top10.csv")


# year filter
years = sorted(by_year["report_year"].unique())
# the slider: give it a (start, end) pair so it has two handles
start, end = st.slider("Years", int(years[0]), int(years[-1]), (int(years[0]), int(years[-1])))
# keeping only the years picked on the slider
view = by_year[(by_year["report_year"] >= start) & (by_year["report_year"] <= end)]


# KPI tiles
# add up the reports
total = view["reports"].sum()
# add up the people affected
people = view["people_affected"].sum()
# hacking reports / all reports x 100
hack_share = view.loc[view["main_type"] == "Hacking/IT Incident", "reports"].sum() / total * 100
# make 3 boxes all organized side by side
c1, c2, c3 = st.columns(3)
# box 1 : Number of reports
c1.metric("Breach reports", f"{total:,}")
# box 2 : People affected, in millions
c2.metric("People affected", f"{people / 1e6:,.0f} million", help = "A few huge breaches make up most of this total")
# box 3 : percent caused by hacking
c3.metric("Share caused by hacking", f"{hack_share:.0f}%")


# chart 1: How the breaches happen over time
# the bar chart: One bar year by year, type is organized by color
fig1 = px.bar(view, x= "report_year", y = "reports", color = "main_type",
              # title
              title = "Reports by year, by breach type",
              # use the readable labels instead of column names
              labels = {"report_year": "Year reported", "reports": "Reports", "main_type": "Type"})
# show it on the page
st.plotly_chart(fig1, width = "stretch", alt = "Breach reports per year, split by breach type; hacking has grown to most reports")

# make the two boxes side by side
left, right = st.columns(2)


# chart 2: who gets hit
# sideways bar chart of who reports
fig2 = px.bar(entity, x="reports", y="entity_type", orientation="h",
              # title and labels
              title="Who reports breaches", labels={"entity_type": "", "reports": "Reports"})
# show it in the left box
left.plotly_chart(fig2, width = "stretch", alt = "Breach reports by type of organization; healthcare providers report the most")


# chart 3: where the hacked data was
# sideways bar chart of where hacked data was kept
fig3 = px.bar(location, x="reports", y="main_location", orientation="h",
              # title and labels
              title="Where the hacked data was", labels={"main_location": "", "reports": "Reports"})
# show it in the right box
right.plotly_chart(fig3, width = "stretch", alt = "Hacking reports by where the data was; network servers are the most common")

# tables: how bad each breach was
# section heading
st.subheader("The 10 biggest breaches (all years)")
# show the top-10 table
st.dataframe(top10, hide_index = True, width= "stretch", alt = "The 10 largest breaches by people affected")


# AI check
# heading for the ai section
st.subheader("Can AI read a breach summary and name the breach type?")
# load the ai scoreboard
scores = pd.read_csv("data/dashboard/ai_scores.csv")
# load the confusion matrix
cm = pd.read_csv("data/dashboard/confusion_matrix.csv", index_col =0)
# make the 2 boxes side by side
a, b = st.columns(2)
# for each row of the scoreboard
for col, rec in zip([a, b], scores.itertuples()):
    # ...show its accuracy in a box.
    col.metric(f"{rec.method} accuracy", f"{rec.accuracy_pct}%", help=f"{rec.rows_scored} reports scored")
# now we draw the confusion matrix as a colored grid
fig4 = px.imshow(cm, text_auto=True, color_continuous_scale = "Blues",
        # label the sides of the grid
        labels={"x": "Claude's guess", "y": "HHS label", "color": "Reports"},
        # giving it a title
        title = "Where does Claude agree with HHS?")
# show it
st.plotly_chart(fig4, width= "stretch", alt = "Grid of HHS label versus Claude's guess; nearly all reports fall on the diagonal, meaning they agree")
