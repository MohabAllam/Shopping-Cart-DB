
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout= 'wide', page_title='Shopping Cart EDA')

st.markdown("<h1 style='text-align: center; color: white;'>Shopping Cart Exploratory Data Analysis</h1>", unsafe_allow_html= True)

# Read the data
df = pd.read_csv('cleaned_df.csv', index_col= 0)

page = st.sidebar.radio('Page', ['Data Overview', 'Univariate Analysis', 'Bivariate Analysis', 'Marketing Report'])

if page == 'Data Overview':

    st.title("📦 E-Commerce Dataset Overview")

    st.dataframe(df)

    st.markdown("""
    This dashboard analyzes customer orders, product details, and sales performance.
    Below is a detailed description of each column used in the dataset.
    """)

    column_descriptions = {
        "customer_id": "Unique identifier for each customer.",
        "gender": "Gender of the customer.",
        "age": "Age of the customer at the time of purchase.",
        "city": "City where the customer is located.",
        "state": "State or region where the customer resides.",
        "order_id": "Unique identifier for each order.",
        "order_date": "Date when the order was placed.",
        "delivery_date": "Date when the order was delivered.",
        "sales_id": "Identifier for the sales transaction or sales representative.",
        "product_id": "Unique identifier for each product.",
        "price_per_unit": "Price of a single unit of the product.",
        "quantity": "Number of units purchased in the order.",
        "total_price": "Total cost of the order (price_per_unit × quantity).",
        "product_type": "Category or type of the product.",
        "product_name": "Name of the product purchased.",
        "size": "Size variant of the product.",
        "colour": "Color variant of the product.",
        "stock": "Available inventory count for the product.",
        "month": "Month extracted from the order date for analysis."
    }

    desc_df = pd.DataFrame(
        column_descriptions.items(),
        columns=["Column Name", "Description"]
    )

    st.subheader("📑 Column Descriptions")
    st.dataframe(desc_df, use_container_width=True)

elif page == 'Univariate Analysis':

    num_tab, cat_tab = st.tabs(['Numerical', 'Categorical'])

    # Numerical
    num_cols = df.select_dtypes(include= 'number').columns.drop(['customer_id', 'order_id', 'sales_id', 'product_id'])
    col = num_tab.selectbox('Select Column', num_cols)
    num_tab.plotly_chart(px.histogram(data_frame= df, x= col, title = col))

    # Categorical
    cat_cols = df.select_dtypes(include= 'object').columns.drop(['order_date', 'delivery_date'])
    col = cat_tab.selectbox('Select Column', cat_cols)
    chart = cat_tab.selectbox('Select Chart', ['Bar', 'Pie'])

    if chart == 'Bar':
        cat_tab.plotly_chart(px.histogram(data_frame= df, x= col, title = col).update_xaxes(categoryorder = 'max descending'))

    elif chart == 'Pie':
        cat_tab.plotly_chart(px.pie(data_frame= df, names= col, title = col))

elif page == 'Bivariate Analysis':

    # Total Revenue per Month
    st.subheader('Total Revenue per each month')
    plot_df = df.groupby('month')['total_price'].sum().reset_index()
    st.plotly_chart(px.line(data_frame= plot_df, x= 'month', y= 'total_price', text= 'total_price'))

    # Total Orders per City
    st.subheader('Total Number of Orders per City')
    plot_df = df.groupby('city')['order_id'].count().sort_values(ascending= False).head(10).reset_index()
    st.plotly_chart(px.bar(data_frame= plot_df, y= 'city', x= 'order_id', labels= {'order_id' : 'Num of Orders'}, text_auto= True))

elif page == 'Marketing Report':

    states_list = ['All States'] + df.state.unique().tolist()

    selected_state = st.sidebar.selectbox('State', states_list)

    if selected_state == 'All States':
        df_filtered = df

    else:
        df_filtered = df[df.state == selected_state]

    # From
    start_date = st.sidebar.date_input('From', min_value = df_filtered.order_date.min(), max_value = df_filtered.order_date.max(), value = df_filtered.order_date.min())
    # To
    end_date = st.sidebar.date_input('To', min_value = df_filtered.order_date.min(), max_value = df_filtered.order_date.max(), value = df_filtered.order_date.max())

    df_filtered = df_filtered[(df_filtered.order_date >= str(start_date)) & (df_filtered.order_date <= str(end_date))]

    n = st.sidebar.slider('Top N Products', min_value = 1, max_value = 30, value = 10, step = 1)

    plot_df = df_filtered.groupby('product_name')['order_id'].count().sort_values(ascending= False).reset_index().head(n)

    st.plotly_chart(px.bar(data_frame= plot_df, y = 'product_name', x= 'order_id',
       labels= {'product_name' : 'Product Name', 'order_id' : 'Num of Orders'}, text_auto= True, title = f'Top {n} Products'))
