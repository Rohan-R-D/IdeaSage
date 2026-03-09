"""
Recommendation Service for SmartSage

Provides personalized project recommendations based on:
- User preferences (domain interests)
- Past interactions
- Trending projects
- Similar projects to recent searches
"""

import json
from database.db import (
    get_user_top_domains,
    get_user_recent_project,
    get_projects_by_domain_and_tags,
    get_trending_projects,
    get_all_projects_paginated,
    increment_project_views,
    record_interaction,
)


def calculate_tag_similarity(user_tags, project_tags):
    """Calculate similarity between two tag lists (0 to 1 scale)."""
    if not user_tags or not project_tags:
        return 0
    
    user_set = set(user_tags)
    project_set = set(project_tags)
    
    if not user_set or not project_set:
        return 0
    
    intersection = len(user_set & project_set)
    union = len(user_set | project_set)
    
    return intersection / union if union > 0 else 0


def parse_project_tags(tags_json):
    """Parse tags from JSON string or list."""
    if isinstance(tags_json, str):
        try:
            return json.loads(tags_json)
        except:
            return []
    elif isinstance(tags_json, list):
        return tags_json
    return []


def format_project_for_response(project):
    """Convert database project row to JSON-ready dict."""
    full_output = {}
    try:
        if project['full_json_output']:
            full_output = json.loads(project['full_json_output'])
    except:
        pass
    
    tags = parse_project_tags(project.get('tags', '[]'))
    
    return {
        'id': project['id'],
        'title': project['project_title'],
        'domain': project['domain'],
        'tags': tags,
        'views': project['views'],
        'summary': full_output.get('summary', ''),
        'created_at': project['created_at'],
    }


def get_personalized_recommendations(user_email, limit=5):
    """
    Get personalized project recommendations for a user.
    
    Strategy:
    1. Get user's top 3 interested domains
    2. For each domain, fetch related projects
    3. Rank by domain match, tag similarity, and trending score
    4. Return top 5 recommendations
    """
    try:
        # Get top domains user is interested in
        top_domains = get_user_top_domains(user_email, limit=3)
        
        if not top_domains:
            # User has no history, return trending projects instead
            return []
        
        candidates = []
        
        for domain_row in top_domains:
            domain = domain_row['domain']
            user_score = domain_row['score']
            
            # Get projects in this domain
            projects = get_projects_by_domain_and_tags(domain, '[]', limit=20)
            
            for proj in projects:
                # Skip if user already created this project
                if proj['user_email'] == user_email:
                    continue
                
                # Calculate recommendation score
                domain_match_score = min(user_score / 10.0, 1.0)  # Normalize to 0-1
                
                # Get user's recent tags
                recent = get_user_recent_project(user_email)
                recent_tags = []
                if recent:
                    recent_tags = parse_project_tags(recent.get('tags', '[]'))
                
                # Calculate tag similarity
                proj_tags = parse_project_tags(proj.get('tags', '[]'))
                tag_sim = calculate_tag_similarity(recent_tags, proj_tags)
                
                # Trending score (normalized)
                trending_boost = min(proj['views'] / 100.0, 1.0)
                
                # Composite score: 50% domain match, 30% tags, 20% trending
                composite_score = (domain_match_score * 0.5 +
                                 tag_sim * 0.3 +
                                 trending_boost * 0.2)
                
                candidates.append({
                    'project': proj,
                    'score': composite_score,
                    'reason': 'Matches your interest in ' + domain
                })
        
        # Sort by score and return top results
        candidates.sort(key=lambda x: x['score'], reverse=True)
        return [format_project_for_response(c['project']) for c in candidates[:limit]]
    
    except Exception as e:
        print(f"Error in get_personalized_recommendations: {e}")
        return []


def get_trending_recommendations(limit=5):
    """
    Get globally trending projects based on engagement metrics.
    
    Trending Score = views*0.5 + saves*0.3 + clicks*0.2
    """
    try:
        trending_projects = get_trending_projects(limit=limit)
        return [format_project_for_response(p) for p in trending_projects]
    except Exception as e:
        print(f"Error in get_trending_recommendations: {e}")
        return []


def get_similar_to_recent(user_email, limit=5):
    """
    Find projects similar to user's most recent search.
    Similar = same tags and domain.
    """
    try:
        recent = get_user_recent_project(user_email)
        if not recent:
            return []
        
        domain = recent['domain']
        tags = parse_project_tags(recent.get('tags', '[]'))
        
        # Get other projects with same domain
        similar_projects = get_projects_by_domain_and_tags(domain, json.dumps(tags), limit=20)
        
        ranked = []
        for proj in similar_projects:
            # Skip if same project or user's own
            if proj['id'] == recent['id'] or proj['user_email'] == user_email:
                continue
            
            # Rank by tag similarity
            proj_tags = parse_project_tags(proj.get('tags', '[]'))
            tag_sim = calculate_tag_similarity(tags, proj_tags)
            
            ranked.append((proj, tag_sim))
        
        # Sort by tag similarity
        ranked.sort(key=lambda x: x[1], reverse=True)
        return [format_project_for_response(p[0]) for p in ranked[:limit]]
    
    except Exception as e:
        print(f"Error in get_similar_to_recent: {e}")
        return []


def record_project_interaction(user_email, project_id, interaction_type):
    """Record a user interaction and return updated recommendations."""
    try:
        record_interaction(user_email, project_id, interaction_type)
        increment_project_views(project_id)
    except Exception as e:
        print(f"Error recording interaction: {e}")
