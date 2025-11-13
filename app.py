#!/usr/bin/env python3
"""
AI Analyst ERP - Streamlit Web Application
Interactive data analysis interface with natural language queries.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Import our custom modules
from agent.ai_agent import AIAnalyst
from db.database import test_connection

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Analyst ERP",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .query-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .result-box {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        border: 1px solid #dee2e6;
    }
    .error-box {
        background-color: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #f5c6cb;
    }
    .success-box {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #c3e6cb;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def initialize_ai_agent():
    """Initialize the AI agent with caching."""
    try:
        return AIAnalyst()
    except Exception as e:
        st.error(f"Failed to initialize AI agent: {e}")
        return None

def render_chart(visualization_data, chart_title):
    """Render appropriate chart based on visualization data."""
    if visualization_data['type'] == 'empty':
        st.info("No data available for visualization")
        return
    
    if visualization_data['type'] == 'table':
        # Display as table
        df = pd.DataFrame(visualization_data['data'])
        st.dataframe(df, use_container_width=True)
    
    elif visualization_data['type'] == 'bar':
        # Bar chart
        fig = px.bar(
            x=visualization_data['x'],
            y=visualization_data['y'],
            title=chart_title,
            labels={
                'x': visualization_data['x_label'],
                'y': visualization_data['y_label']
            }
        )
        fig.update_layout(
            xaxis_tickangle=-45,
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)
    
    elif visualization_data['type'] == 'line':
        # Line chart
        fig = px.line(
            x=visualization_data['x'],
            y=visualization_data['y'],
            title=chart_title,
            labels={
                'x': visualization_data['x_label'],
                'y': visualization_data['y_label']
            }
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    elif visualization_data['type'] == 'pie':
        # Pie chart
        fig = px.pie(
            values=visualization_data['values'],
            names=visualization_data['labels'],
            title=chart_title
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    elif visualization_data['type'] == 'scatter':
        # Scatter plot
        fig = px.scatter(
            x=visualization_data['x'],
            y=visualization_data['y'],
            title=chart_title,
            labels={
                'x': visualization_data['x_label'],
                'y': visualization_data['y_label']
            }
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">🤖 AI Analyst ERP</h1>', unsafe_allow_html=True)
    st.markdown("### Ask questions about your ERP data in natural language")
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 System Status")
        
        # Test database connection
        if st.button("Test Database Connection"):
            with st.spinner("Testing connection..."):
                result = test_connection()
                if result['status'] == 'success':
                    st.success("✅ Database connected!")
                    st.info(f"PostgreSQL: {result['version']}")
                    st.info(f"Tables: {', '.join(result['tables'])}")
                else:
                    st.error(f"❌ Connection failed: {result['error']}")
        
        st.divider()
        
        # Suggested questions
        st.header("💡 Suggested Questions")
        suggested_questions = [
            "Zeig mir den Umsatz pro Monat im letzten Jahr",
            "Welche Kunden haben die meisten Bestellungen aufgegeben?",
            "Wie entwickeln sich die Bestellungen nach Produktkategorie?",
            "Was ist der durchschnittliche Bestellwert?",
            "Welche Produkte sind am beliebtesten?",
            "Zeig mir die Top 10 Kunden nach Umsatz",
            "Wie viele Bestellungen gibt es pro Status?",
            "Welche Produktkategorien haben den höchsten Umsatz?"
        ]
        
        for i, question in enumerate(suggested_questions):
            if st.button(f"{i+1}. {question}", key=f"suggested_{i}"):
                st.session_state.user_question = question
                st.rerun()
        
        st.divider()
        
        # System info
        st.header("ℹ️ System Info")
        st.info("""
        **AI Analyst ERP** uses:
        - OpenAI GPT-4 for natural language processing
        - PostgreSQL for data storage
        - Streamlit for the web interface
        - Plotly for interactive visualizations
        """)
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Query input
        st.markdown('<div class="query-box">', unsafe_allow_html=True)
        user_question = st.text_input(
            "Ask a question about your data:",
            value=st.session_state.get('user_question', ''),
            placeholder="e.g., Zeig mir den Umsatz pro Monat im letzten Jahr",
            help="Ask questions in German or English about customers, orders, products, sales, etc."
        )
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Status", "Ready", "🟢")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Process query
    if user_question and st.button("🔍 Analyze", type="primary"):
        
        # Initialize AI agent
        with st.spinner("Initializing AI agent..."):
            try:
                agent = initialize_ai_agent()
                if agent is None:
                    st.error("❌ Failed to initialize AI agent. Please check your configuration.")
                    return
            except Exception as e:
                st.error(f"❌ Error initializing AI agent: {e}")
                st.info("💡 Please check your OpenAI API key in the .env file")
                return
        
        # Analyze the question
        with st.spinner("🤖 AI is analyzing your question..."):
            result = agent.analyze_question(user_question)
        
        # Display results
        if result['success']:
            st.markdown('<div class="success-box">', unsafe_allow_html=True)
            st.success(f"✅ Query executed successfully! Found {result['row_count']} results.")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Tabs for different views
            tab1, tab2, tab3 = st.tabs(["📊 Visualization", "📋 Data Table", "🔍 SQL Query"])
            
            with tab1:
                st.subheader(f"📈 {result['chart_title']}")
                render_chart(result['visualization_data'], result['chart_title'])
            
            with tab2:
                st.subheader("📋 Raw Data")
                if result['results']:
                    df = pd.DataFrame(result['results'])
                    st.dataframe(df, use_container_width=True)
                    
                    # Download button
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name=f"query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("No data to display")
            
            with tab3:
                st.subheader("🔍 Generated SQL Query")
                st.code(result['sql_query'], language='sql')
                
                st.subheader("💡 Explanation")
                st.info(result['explanation'])
                
                # Query execution time and other metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Results", result['row_count'])
                with col2:
                    st.metric("Chart Type", result['chart_type'].title())
                with col3:
                    st.metric("Status", "Success")
        
        else:
            st.markdown('<div class="error-box">', unsafe_allow_html=True)
            st.error(f"❌ Query failed: {result['error']}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Show the generated SQL even if it failed
            if 'sql_query' in result:
                st.subheader("🔍 Generated SQL Query")
                st.code(result['sql_query'], language='sql')
            
            if 'explanation' in result:
                st.subheader("💡 Explanation")
                st.info(result['explanation'])
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>🤖 AI Analyst ERP - Powered by OpenAI GPT-4 and Streamlit</p>
        <p>Ask natural language questions about your ERP data and get instant insights!</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
