import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import os
import numpy as np
from config import PUBLIC_DATA_DIR


class DashboardVisualizer:
    #Generate static charts using matplotlib and pandas for NetIris dashboard
    
    def __init__(self, output_dir=None):
        self.output_dir = output_dir or os.path.join(PUBLIC_DATA_DIR, "charts")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Set consistent styling
        plt.style.use('seaborn-v0_8-whitegrid')
        plt.rcParams['figure.figsize'] = (12, 6)
        plt.rcParams['font.size'] = 10
        plt.rcParams['axes.titlesize'] = 14
        plt.rcParams['axes.labelsize'] = 12
        
    def generate_all_charts(self, history_df):
        #Generate all dashboard charts from history data
        charts_generated = []
        
        if history_df.empty:
            print("⚠️ No data to visualize")
            return charts_generated
        
        print("\n📊 Generating charts...")
        
        # 1. Time Series Trend
        result = self.plot_time_series(history_df)
        if result:
            charts_generated.append(result)
            print(f"  ✓ Time series chart saved")
        
        # 2. Top Countries Bar Chart
        result = self.plot_top_countries(history_df)
        if result:
            charts_generated.append(result)
            print(f"  ✓ Top countries chart saved")
        
        # 3. Category Distribution Pie Chart
        result = self.plot_category_distribution(history_df)
        if result:
            charts_generated.append(result)
            print(f"  ✓ Category distribution chart saved")
        
        # 4. Source Comparison
        result = self.plot_source_comparison(history_df)
        if result:
            charts_generated.append(result)
            print(f"  ✓ Source comparison chart saved")
        
        # 5. Heatmap: Country vs Category
        result = self.plot_country_category_heatmap(history_df)
        if result:
            charts_generated.append(result)
            print(f"  ✓ Heatmap chart saved")
        
        # 6. Weekly Aggregation Trend
        result = self.plot_weekly_trend(history_df)
        if result:
            charts_generated.append(result)
            print(f"  ✓ Weekly trend chart saved")
        
        print(f"\n✅ Generated {len(charts_generated)} charts in {self.output_dir}")
        return charts_generated
    
    def plot_time_series(self, df, days=90):
        """Plot daily threat events over time"""
        try:
            daily_counts = df.groupby('date')['count'].sum().reset_index()
            daily_counts['date'] = pd.to_datetime(daily_counts['date'])
            
            fig, ax = plt.subplots(figsize=(14, 6))
            ax.plot(daily_counts['date'], daily_counts['count'], 
                    color='#2E86AB', linewidth=2, marker='o', markersize=4)
            ax.fill_between(daily_counts['date'], daily_counts['count'], 
                            alpha=0.15, color='#2E86AB')
            
            ax.set_title('Daily Threat Events (Last 90 Days)', fontsize=16, pad=15)
            ax.set_xlabel('Date', fontsize=12)
            ax.set_ylabel('Number of Events', fontsize=12)
            
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
            ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
            plt.xticks(rotation=45, ha='right')
            
            ax.grid(True, alpha=0.3, linestyle='--')
            plt.tight_layout()
            
            filepath = os.path.join(self.output_dir, 'time_series.png')
            plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close()
            
            return filepath
        except Exception as e:
            print(f"Error creating time series chart: {e}")
            return None
    
    def plot_top_countries(self, df, top_n=15):
        """Plot top N countries by threat count"""
        try:
            country_counts = df.groupby('country')['count'].sum().nlargest(top_n).reset_index()
            
            if country_counts.empty:
                return None
            
            fig, ax = plt.subplots(figsize=(12, 7))
            
            bars = ax.barh(country_counts['country'], country_counts['count'],
                           color=plt.cm.Blues(np.linspace(0.4, 0.9, len(country_counts))))
            
            ax.set_title(f'Top {top_n} Countries by Threat Activity', fontsize=16, pad=15)
            ax.set_xlabel('Total Events', fontsize=12)
            ax.set_ylabel('Country', fontsize=12)
            
            max_count = country_counts['count'].max()
            for i, (_, row) in enumerate(country_counts.iterrows()):
                ax.text(row['count'] + max_count*0.01, 
                       i, f"{int(row['count']):,}", 
                       va='center', fontsize=9, fontweight='bold')
            
            ax.invert_yaxis()
            ax.grid(axis='x', alpha=0.3, linestyle='--')
            
            plt.tight_layout()
            
            filepath = os.path.join(self.output_dir, 'top_countries.png')
            plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close()
            
            return filepath
        except Exception as e:
            print(f"Error creating top countries chart: {e}")
            return None
    
    def plot_category_distribution(self, df):
        """Plot pie chart of threat categories"""
        try:
            category_counts = df.groupby('category')['count'].sum()
            category_counts = category_counts[category_counts > 0]
            
            if len(category_counts) == 0:
                return None
            
            fig, ax = plt.subplots(figsize=(10, 10))
            
            colors = ['#A23B72', '#F18F01', '#C73E1D', '#2E86AB', '#6A994E', '#BC4B51']
            
            wedges, texts, autotexts = ax.pie(
                category_counts.values,
                labels=category_counts.index,
                autopct='%1.1f%%',
                startangle=90,
                colors=colors[:len(category_counts)],
                pctdistance=0.85,
                textprops={'fontsize': 10}
            )
            
            for autotext in autotexts:
                autotext.set_fontweight('bold')
                autotext.set_color('white')
            
            ax.set_title('Threat Category Distribution', fontsize=16, pad=20)
            
            centre_circle = plt.Circle((0, 0), 0.60, fc='white')
            fig.gca().add_artist(centre_circle)
            
            plt.tight_layout()
            
            filepath = os.path.join(self.output_dir, 'category_distribution.png')
            plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close()
            
            return filepath
        except Exception as e:
            print(f"Error creating category distribution chart: {e}")
            return None
    
    def plot_source_comparison(self, df):
        """Compare different data sources over time"""
        try:
            source_daily = df.groupby(['source', 'date'])['count'].sum().reset_index()
            source_daily['date'] = pd.to_datetime(source_daily['date'])
            
            fig, ax = plt.subplots(figsize=(14, 6))
            
            sources = source_daily['source'].unique()
            colors = ['#2E86AB', '#A23B72', '#F18F01', '#6A994E']
            
            for idx, source in enumerate(sources):
                source_data = source_daily[source_daily['source'] == source]
                ax.plot(source_data['date'], source_data['count'],
                       label=source.replace('_', ' ').title(),
                       color=colors[idx % len(colors)],
                       linewidth=2, marker='o', markersize=3)
            
            ax.set_title('Threat Events by Data Source', fontsize=16, pad=15)
            ax.set_xlabel('Date', fontsize=12)
            ax.set_ylabel('Number of Events', fontsize=12)
            
            ax.legend(loc='upper right', framealpha=0.9, fontsize=10)
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
            ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
            plt.xticks(rotation=45, ha='right')
            
            ax.grid(True, alpha=0.3, linestyle='--')
            plt.tight_layout()
            
            filepath = os.path.join(self.output_dir, 'source_comparison.png')
            plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close()
            
            return filepath
        except Exception as e:
            print(f"Error creating source comparison chart: {e}")
            return None
    
    def plot_country_category_heatmap(self, df):
        """Create heatmap showing country vs category"""
        try:
            pivot = df.pivot_table(values='count', index='country', 
                                  columns='category', aggfunc='sum', fill_value=0)
            
            top_countries = df.groupby('country')['count'].sum().nlargest(10).index
            pivot = pivot.loc[top_countries]
            
            if pivot.empty or len(pivot.columns) == 0:
                return None
            
            fig, ax = plt.subplots(figsize=(14, 8))
            
            im = ax.imshow(pivot.values, cmap='YlOrRd', aspect='auto')
            
            ax.set_xticks(range(len(pivot.columns)))
            ax.set_yticks(range(len(pivot.index)))
            ax.set_xticklabels(pivot.columns, rotation=45, ha='right', fontsize=9)
            ax.set_yticklabels(pivot.index, fontsize=9)
            
            cbar = plt.colorbar(im, ax=ax)
            cbar.set_label('Event Count', rotation=270, labelpad=15)
            
            for i in range(len(pivot.index)):
                for j in range(len(pivot.columns)):
                    value = pivot.values[i, j]
                    if value > 0:
                        text_color = 'white' if value > pivot.values.max() * 0.5 else 'black'
                        ax.text(j, i, f'{int(value)}',
                               ha='center', va='center', 
                               fontsize=8, color=text_color, fontweight='bold')
            
            ax.set_title('Threat Activity: Country vs Category', fontsize=16, pad=15)
            ax.set_xlabel('Category', fontsize=12)
            ax.set_ylabel('Country', fontsize=12)
            
            plt.tight_layout()
            
            filepath = os.path.join(self.output_dir, 'country_category_heatmap.png')
            plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close()
            
            return filepath
        except Exception as e:
            print(f"Error creating heatmap: {e}")
            return None
    
    def plot_weekly_trend(self, df):
        """Plot weekly aggregated trend"""
        try:
            df_copy = df.copy()
            df_copy['date'] = pd.to_datetime(df_copy['date'])
            df_copy['week'] = df_copy['date'].dt.isocalendar().week.astype(int)
            df_copy['year'] = df_copy['date'].dt.year
            
            weekly = df_copy.groupby(['year', 'week'])['count'].sum().reset_index()
            weekly['period'] = weekly.apply(lambda x: f"W{x['week']:02d}-{str(x['year'])[2:]}", axis=1)
            
            if weekly.empty:
                return None
            
            fig, ax = plt.subplots(figsize=(14, 6))
            
            bars = ax.bar(weekly['period'], weekly['count'], 
                         color='#6A994E', edgecolor='white', linewidth=0.5)
            
            ax.set_title('Weekly Threat Activity Trend', fontsize=16, pad=15)
            ax.set_xlabel('Week', fontsize=12)
            ax.set_ylabel('Total Events', fontsize=12)
            
            plt.xticks(rotation=45, ha='right', fontsize=9)
            
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{int(height):,}',
                           ha='center', va='bottom', fontsize=8, fontweight='bold')
            
            ax.grid(axis='y', alpha=0.3, linestyle='--')
            plt.tight_layout()
            
            filepath = os.path.join(self.output_dir, 'weekly_trend.png')
            plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close()
            
            return filepath
        except Exception as e:
            print(f"Error creating weekly trend chart: {e}")
            return None