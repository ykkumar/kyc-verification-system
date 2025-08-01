#!/usr/bin/env python3
"""
Setup Example Data for KYC System
Run this after initializing the database to add sample data for testing.
"""

import sqlite3
import uuid
from datetime import datetime, timedelta
import random

def create_sample_data():
    """Create sample KYC verification data for demonstration"""
    
    print("🔧 Setting up example data...")
    
    # Connect to database
    conn = sqlite3.connect('enhanced_kyc.db')
    cursor = conn.cursor()
    
    # Sample data
    sample_users = [
        {
            'full_name': 'John Smith',
            'email': 'john.smith@example.com',
            'phone': '555-0101',
            'decision': 'approved',
            'overall_score': 92.5
        },
        {
            'full_name': 'Sarah Johnson',
            'email': 'sarah.j@example.com', 
            'phone': '555-0102',
            'decision': 'approved',
            'overall_score': 88.7
        },
        {
            'full_name': 'Mike Wilson',
            'email': 'mike.wilson@example.com',
            'phone': '555-0103',
            'decision': 'declined',
            'overall_score': 34.2
        },
        {
            'full_name': 'Emma Davis',
            'email': 'emma.davis@example.com',
            'phone': '555-0104',
            'decision': 'in_progress',
            'overall_score': 0.0
        },
        {
            'full_name': 'Robert Brown',
            'email': 'robert.brown@example.com',
            'phone': '555-0105',
            'decision': 'manual_review',
            'overall_score': 67.3
        }
    ]
    
    # Insert sample records
    for i, user in enumerate(sample_users):
        verification_id = str(uuid.uuid4())
        session_id = str(uuid.uuid4())
        
        # Create timestamps (spread over last 30 days)
        days_ago = random.randint(0, 30)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        cursor.execute("""
            INSERT INTO kyc_records (
                verification_id, session_id, full_name, email, phone,
                decision, overall_score, confidence, reason,
                processing_time_ms, created_at, updated_at,
                ip_address, user_agent, documents_uploaded,
                biometric_captured, risk_level, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            verification_id,
            session_id,
            user['full_name'],
            user['email'],
            user['phone'],
            user['decision'],
            user['overall_score'],
            random.uniform(0.8, 0.95),
            f"KYC verification completed with score {user['overall_score']}",
            random.uniform(1500, 3000),
            created_at.isoformat(),
            created_at.isoformat(),
            '127.0.0.1',
            'KYC_Demo_Client',
            1 if user['decision'] != 'in_progress' else 0,
            1 if user['decision'] == 'approved' else 0,
            'low' if user['decision'] == 'approved' else 'medium',
            user['decision']
        ))
    
    # Add more random historical data
    decisions = ['approved', 'declined', 'manual_review']
    for i in range(15):
        verification_id = str(uuid.uuid4())
        session_id = str(uuid.uuid4())
        
        decision = random.choice(decisions)
        score = random.uniform(30, 95) if decision == 'approved' else random.uniform(10, 70)
        
        days_ago = random.randint(0, 90)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        cursor.execute("""
            INSERT INTO kyc_records (
                verification_id, session_id, full_name, email, phone,
                decision, overall_score, confidence, reason,
                processing_time_ms, created_at, updated_at,
                ip_address, user_agent, documents_uploaded,
                biometric_captured, risk_level, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            verification_id,
            session_id,
            f"Demo User {i+6:03d}",
            f"demo{i+6}@example.com",
            f"555-{i+106:04d}",
            decision,
            score,
            random.uniform(0.7, 0.95),
            f"Automated verification - Score: {score:.1f}",
            random.uniform(1200, 4000),
            created_at.isoformat(),
            created_at.isoformat(),
            '127.0.0.1',
            'KYC_Demo_Client',
            random.randint(0, 1),
            1 if decision == 'approved' else 0,
            random.choice(['low', 'medium', 'high']),
            decision
        ))
    
    conn.commit()
    conn.close()
    
    print("✅ Sample data created successfully!")
    print(f"📊 Added {len(sample_users) + 15} sample records")
    print("🎯 You can now test the dashboard with realistic data")
    print("\n💡 To start the system:")
    print("   1. Run: start_all_services.bat (Windows) or start services manually")
    print("   2. Open: KYC_Dashboard_Compact.html")
    print("   3. Visit: http://localhost:9600 for KYC wizard")

if __name__ == "__main__":
    create_sample_data() 