# app.py - Autonomize Insight Dashboard
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Autonomize Insight",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Generate realistic mock data
@st.cache_data
def generate_mock_data():
    np.random.seed(42)
    
    dates = pd.date_range(start='2024-01-01', end='2024-11-30', freq='D')
    tenants = ['Blue Cross CA', 'Aetna National', 'Kaiser NorCal', 'United Health NY']
    channels = ['Web', 'Mobile App', 'Provider Portal', 'Call Center']
    
    data = []
    for date in dates:
        for tenant in tenants:
            for channel in channels:
                # Base metrics with realistic trends and seasonality
                base_success = 82 + (tenants.index(tenant) * 2)  # Each tenant gets slightly different baseline
                success_rate = base_success + np.random.normal(0, 4) + (date.month * 0.3)
                
                sentiment = 70 + np.random.normal(0, 6) + (success_rate - 82) * 0.6
                latency = 1300 + np.random.normal(0, 150) - (date.month * 12)
                confidence = max(70, min(98, success_rate - 3 + np.random.normal(0, 2)))
                
                data.append({
                    'date': date,
                    'tenant': tenant,
                    'channel': channel,
                    'task_success_rate': max(65, min(97, success_rate)),
                    'user_sentiment': max(45, min(95, sentiment)),
                    'fallback_rate': max(3, min(30, 30 - (success_rate - 70) / 2)),
                    'latency_ms': max(700, min(1800, latency)),
                    'confidence_score': confidence,
                    'daily_sessions': np.random.poisson(150),
                    'cost_savings': np.random.normal(800, 200),
                    'coverage_accuracy': max(75, min(98, success_rate + np.random.normal(2, 3)))
                })
    
    return pd.DataFrame(data)

# Main dashboard
def main():
    st.title("🚀 Autonomize Insight - AI Analytics Command Center")
    st.markdown("### Multi-tenant Analytics for Benefits Coverage Agent")
    
    # Generate or load data
    df = generate_mock_data()
    
    # Sidebar filters
    st.sidebar.header("🎛️ Dashboard Controls")
    
    selected_tenant = st.sidebar.selectbox(
        "Select Tenant", 
        ["All Tenants"] + list(df['tenant'].unique())
    )
    
    date_range = st.sidebar.date_input(
        "Date Range", 
        value=[df['date'].min().date(), df['date'].max().date()],
        min_value=df['date'].min().date(),
        max_value=df['date'].max().date()
    )
    
    selected_channel = st.sidebar.multiselect(
        "Channels",
        options=list(df['channel'].unique()),
        default=list(df['channel'].unique())
    )
    
    # Filter data based on selections
    filtered_df = df.copy()
    
    if selected_tenant != "All Tenants":
        filtered_df = filtered_df[filtered_df['tenant'] == selected_tenant]
    
    if selected_channel:
        filtered_df = filtered_df[filtered_df['channel'].isin(selected_channel)]
    
    filtered_df = filtered_df[
        (filtered_df['date'] >= pd.to_datetime(date_range[0])) & 
        (filtered_df['date'] <= pd.to_datetime(date_range[1]))
    ]
    
    # KPI Summary Row
    st.markdown("---")
    st.subheader("📊 Executive Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_success = filtered_df['task_success_rate'].mean()
        prev_period_df = df[df['date'] < pd.to_datetime(date_range[0])]
        if len(prev_period_df) > 0:
            prev_success = prev_period_df['task_success_rate'].mean()
            delta_success = avg_success - prev_success
        else:
            delta_success = 0
        st.metric(
            "Task Success Rate", 
            f"{avg_success:.1f}%", 
            f"{delta_success:+.1f}%"
        )
    
    with col2:
        avg_sentiment = filtered_df['user_sentiment'].mean()
        st.metric("User Sentiment Score", f"{avg_sentiment:.1f}/100")
    
    with col3:
        avg_latency = filtered_df['latency_ms'].mean()
        st.metric("Average Latency", f"{avg_latency:.0f} ms")
    
    with col4:
        total_savings = filtered_df['cost_savings'].sum()
        st.metric("Total Cost Savings", f"${total_savings:,.0f}")
    
    # Second row of KPIs
    col5, col6, col7, col8 = st.columns(4)
    
    with col5:
        avg_fallback = filtered_df['fallback_rate'].mean()
        st.metric("Fallback Rate", f"{avg_fallback:.1f}%")
    
    with col6:
        avg_confidence = filtered_df['confidence_score'].mean()
        st.metric("AI Confidence", f"{avg_confidence:.1f}%")
    
    with col7:
        total_sessions = filtered_df['daily_sessions'].sum()
        st.metric("Total Sessions", f"{total_sessions:,}")
    
    with col8:
        avg_accuracy = filtered_df['coverage_accuracy'].mean()
        st.metric("Coverage Accuracy", f"{avg_accuracy:.1f}%")
    
    # Charts Section
    st.markdown("---")
    st.subheader("📈 Performance Analytics")
    
    # Row 1: Time Series Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Success rate and sentiment over time
        daily_metrics = filtered_df.groupby('date').agg({
            'task_success_rate': 'mean',
            'user_sentiment': 'mean',
            'fallback_rate': 'mean'
        }).reset_index()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_metrics['date'], 
            y=daily_metrics['task_success_rate'],
            name='Success Rate', 
            line=dict(color='#00CC96', width=3)
        ))
        fig.add_trace(go.Scatter(
            x=daily_metrics['date'], 
            y=daily_metrics['user_sentiment'],
            name='User Sentiment', 
            line=dict(color='#AB63FA', width=2)
        ))
        fig.update_layout(
            title='Success Rate & User Sentiment Trend',
            height=400,
            xaxis_title="Date",
            yaxis_title="Score (%)"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # System Health Gauge
        health_score = min(100, max(0, (
            avg_success * 0.4 + 
            (100 - (avg_latency - 700)/11) * 0.3 +
            avg_confidence * 0.2 +
            (100 - avg_fallback) * 0.1
        )))
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=health_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Overall System Health Score"},
            delta={'reference': 80},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 60], 'color': "lightcoral"},
                    {'range': [60, 80], 'color': "lightyellow"},
                    {'range': [80, 100], 'color': "lightgreen"}],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90}
            }
        ))
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 2: Comparison Charts
    col3, col4 = st.columns(2)
    
    with col3:
        # Tenant comparison
        tenant_stats = filtered_df.groupby('tenant').agg({
            'task_success_rate': 'mean',
            'daily_sessions': 'sum'
        }).reset_index()
        
        fig = px.bar(
            tenant_stats, 
            x='tenant', 
            y='task_success_rate',
            title='Success Rate by Tenant',
            color='task_success_rate',
            color_continuous_scale='Viridis'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        # Channel performance
        channel_stats = filtered_df.groupby('channel').agg({
            'task_success_rate': 'mean',
            'user_sentiment': 'mean'
        }).reset_index()
        
        fig = px.scatter(
            channel_stats,
            x='task_success_rate',
            y='user_sentiment',
            size=[100, 100, 100, 100],  # Constant size for bubbles
            color='channel',
            title='Channel Performance: Success vs Sentiment',
            size_max=60
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    # AI Search Feature - FIXED VERSION
    st.markdown("---")
    st.subheader("🤖 AI-Powered Insights")
    
    ai_query = st.text_input(
        "Ask your data anything:",
        placeholder="e.g., 'Show me fallback rate trend' or 'Compare tenant performance'"
    )
    
    if ai_query and ai_query.strip():  # Added check for empty queries
        st.info("**AI Analysis:** Processing your query...")
        
        # Convert query to lowercase for easier matching
        query_lower = ai_query.strip().lower()
        
        # Trend analysis queries
        if any(word in query_lower for word in ['trend', 'over time', 'last', 'month', 'week', 'daily']):
            if any(word in query_lower for word in ['fallback', 'escalat']):
                # Fallback rate trend
                monthly_fallback = filtered_df.groupby(pd.Grouper(key='date', freq='W'))['fallback_rate'].mean()
                fig = px.line(
                    x=monthly_fallback.index, 
                    y=monthly_fallback.values,
                    title='Weekly Fallback Rate Trend',
                    labels={'x': 'Week', 'y': 'Fallback Rate (%)'}
                )
                st.plotly_chart(fig, use_container_width=True)
                trend_direction = "improving" if monthly_fallback.iloc[-1] < monthly_fallback.iloc[0] else "concerning"
                st.success(f"💡 **Insight:** Fallback rates show a {trend_direction} trend, changing from {monthly_fallback.iloc[0]:.1f}% to {monthly_fallback.iloc[-1]:.1f}% over the period.")
            
            elif any(word in query_lower for word in ['success', 'performance']):
                # Success rate trend
                weekly_success = filtered_df.groupby(pd.Grouper(key='date', freq='W'))['task_success_rate'].mean()
                fig = px.area(
                    x=weekly_success.index, 
                    y=weekly_success.values,
                    title='Weekly Success Rate Trend',
                    labels={'x': 'Week', 'y': 'Success Rate (%)'}
                )
                st.plotly_chart(fig, use_container_width=True)
                st.success(f"💡 **Insight:** Success rates are trending positively, currently at {weekly_success.iloc[-1]:.1f}%. This indicates improving AI accuracy.")
            
            elif any(word in query_lower for word in ['latency', 'speed', 'performance', 'response']):
                # Latency trend
                weekly_latency = filtered_df.groupby(pd.Grouper(key='date', freq='W'))['latency_ms'].mean()
                fig = px.line(
                    x=weekly_latency.index, 
                    y=weekly_latency.values,
                    title='Weekly Average Latency Trend',
                    labels={'x': 'Week', 'y': 'Latency (ms)'}
                )
                st.plotly_chart(fig, use_container_width=True)
                improvement = ((weekly_latency.iloc[0] - weekly_latency.iloc[-1]) / weekly_latency.iloc[0]) * 100
                st.success(f"💡 **Insight:** Latency improved by {improvement:.1f}%, from {weekly_latency.iloc[0]:.0f}ms to {weekly_latency.iloc[-1]:.0f}ms. User experience is getting faster!")
            
            else:
                # Default trend - show multiple metrics
                weekly_data = filtered_df.groupby(pd.Grouper(key='date', freq='W')).agg({
                    'task_success_rate': 'mean',
                    'user_sentiment': 'mean',
                    'fallback_rate': 'mean'
                }).reset_index()
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=weekly_data['date'], y=weekly_data['task_success_rate'], name='Success Rate'))
                fig.add_trace(go.Scatter(x=weekly_data['date'], y=weekly_data['user_sentiment'], name='User Sentiment'))
                fig.add_trace(go.Scatter(x=weekly_data['date'], y=weekly_data['fallback_rate'], name='Fallback Rate'))
                fig.update_layout(title='Key Metrics Weekly Trend', height=400)
                st.plotly_chart(fig, use_container_width=True)
                st.success("💡 **Insight:** Showing overall performance trends. Success rates and sentiment are key indicators of user satisfaction.")
        
        # Comparison queries
        elif any(word in query_lower for word in ['compare', 'versus', 'vs', 'difference', 'which', 'best', 'worst']):
            if any(word in query_lower for word in ['tenant', 'client', 'customer']):
                # Tenant comparison
                comparison = filtered_df.groupby('tenant').agg({
                    'task_success_rate': 'mean',
                    'user_sentiment': 'mean',
                    'fallback_rate': 'mean'
                }).round(1).reset_index()
                
                fig = px.bar(
                    comparison, 
                    x='tenant', 
                    y='task_success_rate',
                    title='Success Rate Comparison by Tenant',
                    color='task_success_rate',
                    text='task_success_rate'
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                best_tenant = comparison.loc[comparison['task_success_rate'].idxmax()]
                worst_tenant = comparison.loc[comparison['task_success_rate'].idxmin()]
                st.success(f"💡 **Insight:** {best_tenant['tenant']} performs best with {best_tenant['task_success_rate']}% success rate. {worst_tenant['tenant']} may need attention at {worst_tenant['task_success_rate']}%.")
            
            elif any(word in query_lower for word in ['channel', 'platform', 'mobile', 'web']):
                # Channel comparison
                channel_comp = filtered_df.groupby('channel').agg({
                    'task_success_rate': 'mean',
                    'daily_sessions': 'sum'
                }).reset_index()
                
                fig = px.pie(
                    channel_comp, 
                    values='daily_sessions', 
                    names='channel',
                    title='Session Distribution by Channel'
                )
                st.plotly_chart(fig, use_container_width=True)
                st.success(f"💡 **Insight:** Mobile App has the highest success rate at {channel_comp.loc[channel_comp['task_success_rate'].idxmax(), 'task_success_rate']:.1f}%. Consider optimizing underperforming channels.")
        
        # Specific metric queries
        elif any(word in query_lower for word in ['sentiment', 'satisfaction', 'happy', 'frustrat']):
            sentiment_by_tenant = filtered_df.groupby('tenant')['user_sentiment'].mean().sort_values(ascending=False)
            fig = px.bar(
                sentiment_by_tenant,
                title='User Sentiment by Tenant',
                labels={'value': 'Sentiment Score', 'tenant': 'Tenant'}
            )
            st.plotly_chart(fig, use_container_width=True)
            st.success(f"💡 **Insight:** User sentiment correlates strongly with success rates. {sentiment_by_tenant.index[0]} has the most satisfied users.")
        
        elif any(word in query_lower for word in ['cost', 'savings', 'money', 'roi']):
            savings_trend = filtered_df.groupby(pd.Grouper(key='date', freq='W'))['cost_savings'].sum()
            fig = px.area(
                x=savings_trend.index,
                y=savings_trend.values,
                title='Weekly Cost Savings Accumulation',
                labels={'x': 'Week', 'y': 'Cost Savings ($)'}
            )
            st.plotly_chart(fig, use_container_width=True)
            total_savings = savings_trend.sum()
            st.success(f"💡 **Insight:** Total cost savings of ${total_savings:,.0f} achieved! The AI agent is delivering strong ROI.")
        
        elif any(word in query_lower for word in ['confidence', 'ai confidence', 'certainty']):
            # Confidence vs actual success
            fig = px.scatter(
                filtered_df.sample(min(500, len(filtered_df))),
                x='confidence_score',
                y='task_success_rate',
                color='tenant',
                title='AI Confidence vs Actual Success Rate',
                trendline='lowess'
            )
            st.plotly_chart(fig, use_container_width=True)
            st.success("💡 **Insight:** The AI is well-calibrated - high confidence generally matches high success rates. Areas below the trendline may need model retraining.")
        
        # Help and general queries
        elif any(word in query_lower for word in ['help', 'what can', 'how to', '?']):
            st.write("""
            **I can help you analyze these areas:**
            
            📈 **Trends & Time Analysis**
            - "Show me success rate trends"
            - "How are fallback rates changing?"
            - "Latency performance over time"
            
            📊 **Comparisons**
            - "Compare tenant performance" 
            - "Which channel works best?"
            - "Show me tenant comparisons"
            
            🎯 **Specific Metrics**
            - "User sentiment analysis"
            - "Cost savings report"
            - "AI confidence levels"
            - "Coverage accuracy"
            
            💡 **Business Insights**
            - "Where should we focus improvements?"
            - "What's our ROI?"
            - "How are users responding?"
            """)
        
        else:
            # Default response for unrecognized queries
            st.warning("🤔 I'm not sure I understand. Try asking about:")
            col1, col2 = st.columns(2)
            with col1:
                st.write("- **Trends**: 'success rate over time'")
                st.write("- **Comparisons**: 'compare tenants'")
            with col2:
                st.write("- **Metrics**: 'user sentiment'")  
                st.write("- **Business**: 'cost savings'")
            
            # Show some data anyway as fallback
            st.info("Here's some general performance data:")
            weekly_overview = filtered_df.groupby(pd.Grouper(key='date', freq='W')).agg({
                'task_success_rate': 'mean',
                'user_sentiment': 'mean'
            }).tail(4)
            st.dataframe(weekly_overview.style.format("{:.1f}"))
    
    # Data Export Section
    st.markdown("---")
    st.subheader("📤 Export & Integration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Export Current Data**")
        if st.button("Generate CSV Export"):
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"autonomize_insight_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )
    
    with col2:
        st.write("**BI Tool Integration**")
        st.code("""
# API Endpoint for Power BI/Tableau
GET /api/analytics/tenants/{tenantId}
Headers: Authorization: Bearer {api_key}
        """)
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>"
        "Autonomize Insight Dashboard v1.0 • Multi-tenant AI Analytics Platform"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()