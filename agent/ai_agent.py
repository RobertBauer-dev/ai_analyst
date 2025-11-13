#!/usr/bin/env python3
"""
AI Agent for natural language to SQL translation and query execution.
Uses OpenAI API to interpret user questions and generate SQL queries.
"""

import os
import json
import re
from typing import Dict, List, Tuple, Optional
from openai import OpenAI
from dotenv import load_dotenv
from importlib import resources

from db.database import get_database_manager

# Load environment variables
load_dotenv()

class AIAnalyst:
    """AI-powered analyst for ERP data queries."""
    
    def __init__(self):
        """Initialize the AI analyst with OpenAI client and database connection."""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or api_key == 'your_openai_api_key_here':
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in .env file")
        
        self.client = OpenAI(api_key=api_key)
        self.db_manager = get_database_manager()
        self.table_schema = self._get_table_schema()

    def analyze_question(self, user_question: str) -> Dict:
        """
        Complete analysis pipeline: question -> SQL -> execution -> results.
        
        Args:
            user_question: Natural language question
            
        Returns:
            Dictionary with query info, results, and visualization data
        """
        print(f"🔍 Analyzing question: {user_question}")
        
        # Step 1: Generate SQL query
        query_info = self.generate_sql_query(user_question)
        print(f"📝 Generated SQL: {query_info['sql_query']}")
        
        # Step 2: Execute query
        results, error = self.execute_query(query_info['sql_query'])
        
        if error:
            return {
                'success': False,
                'error': error,
                'sql_query': query_info['sql_query'],
                'explanation': query_info['explanation']
            }
        
        print(f"✅ Query executed successfully, returned {len(results)} rows")
        
        # Step 3: Prepare visualization data
        visualization_data = self._prepare_visualization_data(
            results, 
            query_info['chart_type'],
            query_info['chart_title']
        )
        
        return {
            'success': True,
            'sql_query': query_info['sql_query'],
            'explanation': query_info['explanation'],
            'chart_type': query_info['chart_type'],
            'chart_title': query_info['chart_title'],
            'results': results,
            'visualization_data': visualization_data,
            'row_count': len(results)
        }
    
    def generate_sql_query(self, user_question: str) -> Dict:
        """
        Generate SQL query from natural language question.
        
        Args:
            user_question: Natural language question about the data
            
        Returns:
            Dictionary containing SQL query, explanation, and chart type
        """

        system_prompt = self._get_system_prompt()
        user_prompt = self._get_user_prompt(user_question)

        try:
            response = self._call_openai(system_prompt, user_prompt)
            content = response.choices[0].message.content.strip()
            return self._parse_ai_response(content)

        except Exception as e:
            # Zentraler Error Handler
            print(f"AI query generation error: {e}")
            return self._error_response(str(e))
    
    def execute_query(self, sql_query: str) -> Tuple[List[Dict], Optional[str]]:
        """
        Execute SQL query and return results.
        
        Args:
            sql_query: SQL query to execute
            
        Returns:
            Tuple of (results, error_message)
        """
        try:
            # Basic SQL injection protection
            dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE']
            sql_upper = sql_query.upper()
            
            for keyword in dangerous_keywords:
                if keyword in sql_upper:
                    return [], f"Query contains potentially dangerous keyword: {keyword}"
            
            # Execute the query
            results = self.db_manager.execute_query(sql_query)
            return results, None
            
        except Exception as e:
            error_msg = f"Query execution error: {str(e)}"
            print(error_msg)
            return [], error_msg
    
    def get_suggested_questions(self) -> List[str]:
        """Load suggested questions from package resource file. Get a list of suggested questions for the user."""
        try:
            text = resources.read_text("agent.prompts", "suggested_questions.json")
            return json.loads(text)
        except Exception as e:
            print(f"Error loading suggested questions: {e}")
            return []

    def _get_table_schema(self) -> str:
        """Get the database schema information for context."""
        try:
            table_info = self.db_manager.get_table_info()
            schema_info = {}
            
            for info in table_info:
                table_name = info['table_name']
                if table_name not in schema_info:
                    schema_info[table_name] = []
                
                schema_info[table_name].append({
                    'column': info['column_name'],
                    'type': info['data_type'],
                    'nullable': info['is_nullable'] == 'YES'
                })
            
            # Format schema for AI context
            schema_text = "Database Schema:\n"
            for table, columns in schema_info.items():
                schema_text += f"\n{table}:\n"
                for col in columns:
                    nullable = "NULL" if col['nullable'] else "NOT NULL"
                    schema_text += f"  - {col['column']} ({col['type']}) {nullable}\n"
            
            return schema_text
            
        except Exception as e:
            print(f"Warning: Could not fetch schema: {e}")
            return "Database schema not available"

    def _get_sample_data(self) -> str:
        """Get sample data from each table for better context."""
        try:
            sample_data = {}
            tables = ['customers', 'products', 'orders', 'order_items']
            
            for table in tables:
                try:
                    data = self.db_manager.get_sample_data(table, limit=3)
                    if data:
                        sample_data[table] = data
                except:
                    continue
            
            if sample_data:
                sample_text = "\nSample Data:\n"
                for table, rows in sample_data.items():
                    sample_text += f"\n{table} (sample):\n"
                    for row in rows[:2]:  # Show max 2 rows
                        sample_text += f"  {dict(row)}\n"
                return sample_text
            return ""
            
        except Exception as e:
            print(f"Warning: Could not fetch sample data: {e}")
            return ""

    def _get_system_prompt(self) -> str:
        sample_data = self._get_sample_data()
        return self._read_system_prompt_file().format(
            schema=self.table_schema,
            sample=sample_data
        )

    def _read_system_prompt_file(self) -> str:
        try:
            return resources.read_text("agent.prompts", "system_prompt.txt")
        except Exception as e:
            print(f"Error loading system prompt: {e}")
            return ""

    def _get_user_prompt(self, user_question: str) -> str:
        return f"Convert this question to SQL: {user_question}"

    def _call_openai(self, system_prompt: str, user_prompt: str) -> str:
        return self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            max_tokens=1000
        )

    def _parse_ai_response(self, content: str) -> Dict:
        """
        Extract JSON or fall back to raw SQL if JSON parsing fails.
        """
        try:
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())

            # Fallback: kein JSON → SQL direkt zurückgeben
            return {
                "sql_query": content,
                "explanation": "AI-generated SQL query (non-JSON response)",
                "chart_type": "table",
                "chart_title": "Query Results",
            }

        except Exception as e:
            # Falls JSON kaputt ist → Fehlermeldung durchreichen
            raise ValueError(f"JSON parsing failed: {e}") from e

    def _error_response(self, message: str) -> Dict:
        return {
            "sql_query": "SELECT 1 as error",
            "explanation": f"Error generating query: {message}",
            "chart_type": "table",
            "chart_title": "Error",
        }

    def _prepare_visualization_data(self, results: List[Dict], chart_type: str, title: str) -> Dict:
            """Prepare data for visualization based on chart type."""
            if not results:
                return {'type': 'empty', 'message': 'No data to visualize'}
            
            # Get column names
            columns = list(results[0].keys()) if results else []
            
            # Prepare data based on chart type
            if chart_type == 'bar' and len(columns) >= 2:
                # For bar charts, use first two columns
                x_data = [row[columns[0]] for row in results]
                y_data = [row[columns[1]] for row in results]
                return {
                    'type': 'bar',
                    'x': x_data,
                    'y': y_data,
                    'x_label': columns[0],
                    'y_label': columns[1],
                    'title': title
                }
            
            elif chart_type == 'line' and len(columns) >= 2:
                # For line charts, use first two columns
                x_data = [row[columns[0]] for row in results]
                y_data = [row[columns[1]] for row in results]
                return {
                    'type': 'line',
                    'x': x_data,
                    'y': y_data,
                    'x_label': columns[0],
                    'y_label': columns[1],
                    'title': title
                }
            
            elif chart_type == 'pie' and len(columns) >= 2:
                # For pie charts, use first two columns
                labels = [str(row[columns[0]]) for row in results]
                values = [row[columns[1]] for row in results]
                return {
                    'type': 'pie',
                    'labels': labels,
                    'values': values,
                    'title': title
                }
            
            else:
                # Default to table view
                return {
                    'type': 'table',
                    'columns': columns,
                    'data': results,
                    'title': title
                }

def test_ai_agent():
    """Test the AI agent with sample questions."""
    print("🤖 Testing AI Agent...")
    
    try:
        agent = AIAnalyst()
        
        # Test questions
        test_questions = [
            "Zeig mir die Top 5 Kunden nach Umsatz",
            "Wie viele Produkte gibt es pro Kategorie?",
            "Was ist der Gesamtumsatz aller Bestellungen?"
        ]
        
        for question in test_questions:
            print(f"\n📝 Question: {question}")
            result = agent.analyze_question(question)
            
            if result['success']:
                print(f"✅ SQL: {result['sql_query']}")
                print(f"📊 Results: {result['row_count']} rows")
                print(f"📈 Chart: {result['chart_type']}")
            else:
                print(f"❌ Error: {result['error']}")
                
    except Exception as e:
        print(f"❌ AI Agent test failed: {e}")

if __name__ == "__main__":
    test_ai_agent()
