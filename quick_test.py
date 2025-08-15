#!/usr/bin/env python3

import sys
import os
from supabase import create_client, Client
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("❌ Missing environment variables")
    sys.exit(1)

# Create Supabase client
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

print("🔍 Testing Supabase connection and search...")

# 1. Check what documents exist
print("\n📚 Documents in database:")
try:
    response = supabase.table("documents").select("id, content, metadata").execute()
    print(f"Found {len(response.data)} documents")
    
    for i, doc in enumerate(response.data):
        metadata = doc.get('metadata', {})
        title = metadata.get('title', f'Doc {doc["id"]}')
        content_preview = doc['content'][:100] + '...' if len(doc['content']) > 100 else doc['content']
        print(f"\n📄 Document {i+1}:")
        print(f"   ID: {doc['id']}")
        print(f"   Title: {title}")
        print(f"   Content: {content_preview}")
        
except Exception as e:
    print(f"❌ Error accessing database: {e}")
    sys.exit(1)

# 2. Test search functionality
print("\n🧪 Testing search for 'Fiora'...")
try:
    embeddings = OpenAIEmbeddings()
    
    query = "What are the best 5 champions against Fiora?"
    print(f"Query: {query}")
    
    # Generate embedding
    query_embedding = embeddings.embed_query(query)
    print(f"✅ Generated embedding (length: {len(query_embedding)})")
    
    # Test with very low threshold
    response = supabase.rpc(
        'match_documents',
        {
            'query_embedding': query_embedding,
            'match_threshold': 0.1,  # Very low threshold
            'match_count': 10
        }
    ).execute()
    
    print(f"📊 Search results: {len(response.data) if response.data else 0}")
    
    if response.data:
        for i, item in enumerate(response.data):
            metadata = item.get('metadata', {})
            title = metadata.get('title', f"Doc {item.get('id', i)}")
            similarity = item.get('similarity', 0)
            content_preview = item['content'][:200] + "..." if len(item['content']) > 200 else item['content']
            print(f"\n📄 Result {i+1}:")
            print(f"   Title: {title}")
            print(f"   Similarity: {similarity:.4f}")
            print(f"   Content: {content_preview}")
    else:
        print("❌ No search results found")
        
except Exception as e:
    print(f"❌ Search test error: {e}")

print("\n✅ Test completed!")