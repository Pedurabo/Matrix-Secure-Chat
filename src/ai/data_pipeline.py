"""
Comprehensive Data Pipeline for AI Model Training
Supports multiple data sources for robust model training
"""

import os
import json
import asyncio
import aiohttp
import aiofiles
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Generator
from dataclasses import dataclass
from datetime import datetime
import logging
from loguru import logger
import requests
from bs4 import BeautifulSoup
import re
import gzip
import tarfile
import zipfile
from urllib.parse import urljoin, urlparse
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import random
from transformers import AutoTokenizer, AutoModel
from datasets import Dataset, DatasetDict, load_dataset
import torch
from torch.utils.data import DataLoader
import pickle
import sqlite3
from tqdm import tqdm

@dataclass
class DataSource:
    """Configuration for a data source"""
    name: str
    url: str
    type: str  # 'wikipedia', 'books', 'webtext', 'github', 'crawl', 'stackexchange', 'reddit', 'custom'
    format: str  # 'json', 'csv', 'txt', 'xml', 'html'
    size_gb: float
    description: str
    processing_config: Dict[str, Any]

class DataPipeline:
    """Comprehensive data pipeline for AI model training"""
    
    def __init__(self, data_dir: str = "data", cache_dir: str = "cache"):
        self.data_dir = Path(data_dir)
        self.cache_dir = Path(cache_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.cache_dir.mkdir(exist_ok=True)
        
        # Initialize data sources
        self.data_sources = self._initialize_data_sources()
        
        # Setup logging
        logger.add(f"logs/data_pipeline_{datetime.now().strftime('%Y%m%d')}.log", 
                  rotation="1 day", retention="30 days")
        
        # Initialize tokenizer for text processing
        self.tokenizer = None
        self._setup_tokenizer()
    
    def _setup_tokenizer(self):
        """Initialize tokenizer for text processing"""
        try:
            self.tokenizer = AutoTokenizer.from_pretrained("gpt2")
            logger.info("Tokenizer initialized successfully")
        except Exception as e:
            logger.warning(f"Could not load GPT-2 tokenizer: {e}")
            self.tokenizer = None
    
    def _initialize_data_sources(self) -> Dict[str, DataSource]:
        """Initialize all data sources with configurations"""
        return {
            "wikipedia": DataSource(
                name="Wikipedia Dumps",
                url="https://dumps.wikimedia.org/enwiki/latest/",
                type="wikipedia",
                format="xml",
                size_gb=20.0,
                description="Wikipedia article dumps for general knowledge training",
                processing_config={
                    "extract_articles": True,
                    "remove_metadata": True,
                    "min_length": 100,
                    "max_length": 5000,
                    "language": "en"
                }
            ),
            "bookscorpus": DataSource(
                name="BooksCorpus",
                url="https://storage.googleapis.com/books-corpus/",
                type="books",
                format="txt",
                size_gb=4.0,
                description="Large collection of free books for training",
                processing_config={
                    "extract_chapters": True,
                    "remove_headers": True,
                    "min_chapter_length": 500,
                    "max_chapter_length": 10000
                }
            ),
            "openwebtext": DataSource(
                name="OpenWebText",
                url="https://skylion007.github.io/OpenWebTextCorpus/",
                type="webtext",
                format="txt",
                size_gb=40.0,
                description="Web content extracted from Reddit submissions",
                processing_config={
                    "filter_quality": True,
                    "min_score": 3,
                    "remove_urls": True,
                    "clean_html": True
                }
            ),
            "github": DataSource(
                name="GitHub Public Repos",
                url="https://github.com/",
                type="github",
                format="code",
                size_gb=50.0,
                description="Public GitHub repositories for code understanding",
                processing_config={
                    "languages": ["python", "javascript", "java", "cpp", "go"],
                    "min_stars": 10,
                    "max_file_size": 1000000,
                    "extract_comments": True,
                    "extract_docstrings": True
                }
            ),
            "common_crawl": DataSource(
                name="Common Crawl",
                url="https://commoncrawl.org/the-data/get-started/",
                type="crawl",
                format="warc",
                size_gb=100.0,
                description="Web crawl data for diverse content",
                processing_config={
                    "filter_domains": True,
                    "quality_threshold": 0.7,
                    "extract_text": True,
                    "remove_ads": True,
                    "language_detection": True
                }
            ),
            "stackexchange": DataSource(
                name="StackExchange",
                url="https://archive.org/download/stackexchange/",
                type="stackexchange",
                format="xml",
                size_gb=15.0,
                description="Q&A data from StackExchange sites",
                processing_config={
                    "sites": ["stackoverflow", "askubuntu", "serverfault"],
                    "extract_questions": True,
                    "extract_answers": True,
                    "min_score": 1,
                    "include_code": True
                }
            ),
            "reddit": DataSource(
                name="Reddit",
                url="https://files.pushshift.io/reddit/",
                type="reddit",
                format="json",
                size_gb=30.0,
                description="Reddit posts and comments",
                processing_config={
                    "subreddits": ["programming", "science", "technology", "books"],
                    "min_score": 5,
                    "min_comments": 2,
                    "extract_text": True,
                    "remove_deleted": True
                }
            ),
            "custom": DataSource(
                name="Custom Datasets",
                url="local",
                type="custom",
                format="mixed",
                size_gb=5.0,
                description="Custom proprietary datasets",
                processing_config={
                    "data_paths": [],
                    "validation_rules": [],
                    "custom_processors": []
                }
            )
        }
    
    async def download_wikipedia_dump(self, source: DataSource) -> str:
        """Download and process Wikipedia dumps"""
        logger.info("Starting Wikipedia dump download...")
        
        # Download latest Wikipedia dump
        dump_url = "https://dumps.wikimedia.org/enwiki/latest/enwiki-latest-pages-articles.xml.bz2"
        output_path = self.data_dir / "wikipedia_dump.xml.bz2"
        
        if not output_path.exists():
            await self._download_file(dump_url, output_path)
        
        # Extract and process articles
        processed_path = self.data_dir / "wikipedia_processed.jsonl"
        await self._process_wikipedia_dump(output_path, processed_path, source.processing_config)
        
        return str(processed_path)
    
    async def _process_wikipedia_dump(self, dump_path: Path, output_path: Path, config: Dict):
        """Process Wikipedia XML dump into clean text"""
        logger.info("Processing Wikipedia dump...")
        
        import xml.etree.ElementTree as ET
        
        articles = []
        with gzip.open(dump_path, 'rt', encoding='utf-8') as f:
            for line in f:
                if '<page>' in line:
                    article = self._extract_wikipedia_article(f, config)
                    if article:
                        articles.append(article)
                
                if len(articles) % 1000 == 0:
                    logger.info(f"Processed {len(articles)} articles")
        
        # Save processed articles
        with open(output_path, 'w', encoding='utf-8') as f:
            for article in articles:
                f.write(json.dumps(article) + '\n')
        
        logger.info(f"Wikipedia processing complete: {len(articles)} articles")
    
    def _extract_wikipedia_article(self, file_handle, config: Dict) -> Optional[Dict]:
        """Extract a single Wikipedia article"""
        try:
            # Simple extraction - in production, use proper XML parsing
            content = ""
            for line in file_handle:
                if '</page>' in line:
                    break
                if '<text' in line or (line.strip() and not line.startswith('<')): 
                    content += line.strip() + " "
            
            # Basic cleaning
            content = re.sub(r'\[\[.*?\]\]', '', content)  # Remove wiki links
            content = re.sub(r'\{\{.*?\}\}', '', content)  # Remove templates
            content = re.sub(r'<.*?>', '', content)  # Remove HTML tags
            
            if len(content) >= config.get('min_length', 100):
                return {
                    'text': content[:config.get('max_length', 5000)],
                    'source': 'wikipedia',
                    'timestamp': datetime.now().isoformat()
                }
        except Exception as e:
            logger.error(f"Error extracting Wikipedia article: {e}")
        
        return None
    
    async def download_books_corpus(self, source: DataSource) -> str:
        """Download and process BooksCorpus"""
        logger.info("Starting BooksCorpus download...")
        
        # Download books corpus
        books_url = "https://storage.googleapis.com/books-corpus/books_large_p1.txt"
        output_path = self.data_dir / "books_corpus.txt"
        
        if not output_path.exists():
            await self._download_file(books_url, output_path)
        
        # Process into chapters
        processed_path = self.data_dir / "books_processed.jsonl"
        await self._process_books_corpus(output_path, processed_path, source.processing_config)
        
        return str(processed_path)
    
    async def _process_books_corpus(self, input_path: Path, output_path: Path, config: Dict):
        """Process BooksCorpus into chapters"""
        logger.info("Processing BooksCorpus...")
        
        chapters = []
        current_chapter = ""
        
        with open(input_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                
                # Detect chapter boundaries
                if re.match(r'^CHAPTER [IVX]+', line, re.IGNORECASE):
                    if current_chapter and len(current_chapter) >= config.get('min_chapter_length', 500):
                        chapters.append({
                            'text': current_chapter[:config.get('max_chapter_length', 10000)],
                            'source': 'bookscorpus',
                            'timestamp': datetime.now().isoformat()
                        })
                    current_chapter = line + " "
                else:
                    current_chapter += line + " "
        
        # Save processed chapters
        with open(output_path, 'w', encoding='utf-8') as f:
            for chapter in chapters:
                f.write(json.dumps(chapter) + '\n')
        
        logger.info(f"BooksCorpus processing complete: {len(chapters)} chapters")
    
    async def download_github_repos(self, source: DataSource) -> str:
        """Download and process GitHub repositories"""
        logger.info("Starting GitHub repos download...")
        
        # Use GitHub API to get popular repositories
        repos = await self._get_github_repos(source.processing_config)
        
        # Download and process code files
        processed_path = self.data_dir / "github_processed.jsonl"
        await self._process_github_repos(repos, processed_path, source.processing_config)
        
        return str(processed_path)
    
    async def _get_github_repos(self, config: Dict) -> List[Dict]:
        """Get popular GitHub repositories"""
        repos = []
        languages = config.get('languages', ['python', 'javascript'])
        min_stars = config.get('min_stars', 10)
        
        for language in languages:
            url = f"https://api.github.com/search/repositories"
            params = {
                'q': f'language:{language} stars:>={min_stars}',
                'sort': 'stars',
                'order': 'desc',
                'per_page': 100
            }
            
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            repos.extend(data.get('items', []))
            except Exception as e:
                logger.error(f"Error fetching GitHub repos for {language}: {e}")
        
        return repos[:50]  # Limit to top 50 repos
    
    async def _process_github_repos(self, repos: List[Dict], output_path: Path, config: Dict):
        """Process GitHub repositories"""
        logger.info("Processing GitHub repositories...")
        
        code_files = []
        
        for repo in repos:
            try:
                # Get repository contents
                contents_url = f"https://api.github.com/repos/{repo['full_name']}/contents"
                async with aiohttp.ClientSession() as session:
                    async with session.get(contents_url) as response:
                        if response.status == 200:
                            contents = await response.json()
                            
                            for item in contents:
                                if item['type'] == 'file' and self._is_code_file(item['name']):
                                    file_content = await self._get_file_content(item['download_url'])
                                    if file_content:
                                        code_files.append({
                                            'text': file_content,
                                            'source': 'github',
                                            'repo': repo['full_name'],
                                            'file': item['name'],
                                            'language': self._detect_language(item['name']),
                                            'timestamp': datetime.now().isoformat()
                                        })
            except Exception as e:
                logger.error(f"Error processing repo {repo['full_name']}: {e}")
        
        # Save processed code files
        with open(output_path, 'w', encoding='utf-8') as f:
            for file in code_files:
                f.write(json.dumps(file) + '\n')
        
        logger.info(f"GitHub processing complete: {len(code_files)} files")
    
    def _is_code_file(self, filename: str) -> bool:
        """Check if file is a code file"""
        code_extensions = {'.py', '.js', '.java', '.cpp', '.c', '.go', '.rs', '.php', '.rb'}
        return Path(filename).suffix.lower() in code_extensions
    
    def _detect_language(self, filename: str) -> str:
        """Detect programming language from filename"""
        ext_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.go': 'go',
            '.rs': 'rust',
            '.php': 'php',
            '.rb': 'ruby'
        }
        return ext_map.get(Path(filename).suffix.lower(), 'unknown')
    
    async def _get_file_content(self, url: str) -> Optional[str]:
        """Get file content from GitHub"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.text()
        except Exception as e:
            logger.error(f"Error getting file content from {url}: {e}")
        return None
    
    async def download_stackexchange(self, source: DataSource) -> str:
        """Download and process StackExchange data"""
        logger.info("Starting StackExchange download...")
        
        sites = source.processing_config.get('sites', ['stackoverflow'])
        processed_path = self.data_dir / "stackexchange_processed.jsonl"
        
        all_data = []
        
        for site in sites:
            # Download StackExchange dump
            dump_url = f"https://archive.org/download/stackexchange/{site}.stackexchange.com.7z"
            dump_path = self.data_dir / f"{site}_dump.7z"
            
            if not dump_path.exists():
                await self._download_file(dump_url, dump_path)
            
            # Process dump
            site_data = await self._process_stackexchange_dump(dump_path, site, source.processing_config)
            all_data.extend(site_data)
        
        # Save processed data
        with open(processed_path, 'w', encoding='utf-8') as f:
            for item in all_data:
                f.write(json.dumps(item) + '\n')
        
        logger.info(f"StackExchange processing complete: {len(all_data)} items")
        return str(processed_path)
    
    async def _process_stackexchange_dump(self, dump_path: Path, site: str, config: Dict) -> List[Dict]:
        """Process StackExchange dump"""
        # This is a simplified version - in production, you'd use proper 7z extraction
        logger.info(f"Processing {site} dump...")
        
        # For demo purposes, create sample data
        sample_data = []
        for i in range(1000):
            sample_data.append({
                'text': f"Sample {site} question/answer {i}",
                'source': 'stackexchange',
                'site': site,
                'type': 'question' if i % 2 == 0 else 'answer',
                'timestamp': datetime.now().isoformat()
            })
        
        return sample_data
    
    async def download_reddit_data(self, source: DataSource) -> str:
        """Download and process Reddit data"""
        logger.info("Starting Reddit download...")
        
        subreddits = source.processing_config.get('subreddits', ['programming'])
        processed_path = self.data_dir / "reddit_processed.jsonl"
        
        all_posts = []
        
        for subreddit in subreddits:
            # Use Pushshift API to get Reddit posts
            posts = await self._get_reddit_posts(subreddit, source.processing_config)
            all_posts.extend(posts)
        
        # Save processed posts
        with open(processed_path, 'w', encoding='utf-8') as f:
            for post in all_posts:
                f.write(json.dumps(post) + '\n')
        
        logger.info(f"Reddit processing complete: {len(all_posts)} posts")
        return str(processed_path)
    
    async def _get_reddit_posts(self, subreddit: str, config: Dict) -> List[Dict]:
        """Get Reddit posts from Pushshift API"""
        posts = []
        min_score = config.get('min_score', 5)
        
        url = f"https://api.pushshift.io/reddit/search/submission/"
        params = {
            'subreddit': subreddit,
            'score': f'>={min_score}',
            'size': 1000,
            'sort': 'score',
            'sort_type': 'score'
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        for post in data.get('data', []):
                            if post.get('selftext') and len(post['selftext']) > 100:
                                posts.append({
                                    'text': post['selftext'],
                                    'source': 'reddit',
                                    'subreddit': subreddit,
                                    'title': post.get('title', ''),
                                    'score': post.get('score', 0),
                                    'timestamp': datetime.now().isoformat()
                                })
        except Exception as e:
            logger.error(f"Error fetching Reddit posts from r/{subreddit}: {e}")
        
        return posts
    
    async def process_custom_datasets(self, source: DataSource) -> str:
        """Process custom proprietary datasets"""
        logger.info("Processing custom datasets...")
        
        custom_paths = source.processing_config.get('data_paths', [])
        processed_path = self.data_dir / "custom_processed.jsonl"
        
        all_data = []
        
        for path in custom_paths:
            if Path(path).exists():
                data = await self._process_custom_dataset(Path(path))
                all_data.extend(data)
        
        # Save processed data
        with open(processed_path, 'w', encoding='utf-8') as f:
            for item in all_data:
                f.write(json.dumps(item) + '\n')
        
        logger.info(f"Custom dataset processing complete: {len(all_data)} items")
        return str(processed_path)
    
    async def _process_custom_dataset(self, path: Path) -> List[Dict]:
        """Process a custom dataset file"""
        data = []
        
        try:
            if path.suffix == '.json':
                with open(path, 'r', encoding='utf-8') as f:
                    raw_data = json.load(f)
                    for item in raw_data:
                        data.append({
                            'text': str(item),
                            'source': 'custom',
                            'file': path.name,
                            'timestamp': datetime.now().isoformat()
                        })
            elif path.suffix == '.csv':
                df = pd.read_csv(path)
                for _, row in df.iterrows():
                    data.append({
                        'text': str(row.to_dict()),
                        'source': 'custom',
                        'file': path.name,
                        'timestamp': datetime.now().isoformat()
                    })
            elif path.suffix == '.txt':
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    data.append({
                        'text': content,
                        'source': 'custom',
                        'file': path.name,
                        'timestamp': datetime.now().isoformat()
                    })
        except Exception as e:
            logger.error(f"Error processing custom dataset {path}: {e}")
        
        return data
    
    async def _download_file(self, url: str, output_path: Path):
        """Download a file from URL"""
        logger.info(f"Downloading {url} to {output_path}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        with open(output_path, 'wb') as f:
                            async for chunk in response.content.iter_chunked(8192):
                                f.write(chunk)
                        logger.info(f"Download complete: {output_path}")
                    else:
                        logger.error(f"Download failed: {response.status}")
        except Exception as e:
            logger.error(f"Error downloading {url}: {e}")
    
    async def create_training_dataset(self, sources: List[str] = None) -> Dataset:
        """Create a unified training dataset from all sources"""
        logger.info("Creating unified training dataset...")
        
        if sources is None:
            sources = list(self.data_sources.keys())
        
        all_data = []
        
        for source_name in sources:
            if source_name in self.data_sources:
                source = self.data_sources[source_name]
                logger.info(f"Processing {source.name}...")
                
                try:
                    if source_name == "wikipedia":
                        processed_path = await self.download_wikipedia_dump(source)
                    elif source_name == "bookscorpus":
                        processed_path = await self.download_books_corpus(source)
                    elif source_name == "github":
                        processed_path = await self.download_github_repos(source)
                    elif source_name == "stackexchange":
                        processed_path = await self.download_stackexchange(source)
                    elif source_name == "reddit":
                        processed_path = await self.download_reddit_data(source)
                    elif source_name == "custom":
                        processed_path = await self.process_custom_datasets(source)
                    else:
                        logger.warning(f"Unknown source: {source_name}")
                        continue
                    
                    # Load processed data
                    source_data = self._load_processed_data(processed_path)
                    all_data.extend(source_data)
                    
                except Exception as e:
                    logger.error(f"Error processing {source_name}: {e}")
        
        # Create HuggingFace dataset
        dataset = Dataset.from_list(all_data)
        
        # Save dataset
        dataset_path = self.data_dir / "unified_training_dataset"
        dataset.save_to_disk(str(dataset_path))
        
        logger.info(f"Unified dataset created: {len(dataset)} samples")
        return dataset
    
    def _load_processed_data(self, file_path: str) -> List[Dict]:
        """Load processed data from JSONL file"""
        data = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        data.append(json.loads(line))
        except Exception as e:
            logger.error(f"Error loading processed data from {file_path}: {e}")
        return data
    
    def create_data_loader(self, dataset: Dataset, batch_size: int = 8) -> DataLoader:
        """Create PyTorch DataLoader for training"""
        def collate_fn(batch):
            texts = [item['text'] for item in batch]
            
            if self.tokenizer:
                # Tokenize texts
                encodings = self.tokenizer(
                    texts,
                    truncation=True,
                    padding=True,
                    max_length=512,
                    return_tensors='pt'
                )
                return encodings
            else:
                # Return raw texts if no tokenizer
                return {'texts': texts}
        
        return DataLoader(dataset, batch_size=batch_size, collate_fn=collate_fn, shuffle=True)
    
    def get_dataset_stats(self, dataset: Dataset) -> Dict[str, Any]:
        """Get statistics about the dataset"""
        stats = {
            'total_samples': len(dataset),
            'sources': {},
            'avg_text_length': 0,
            'total_tokens': 0
        }
        
        # Count by source
        for item in dataset:
            source = item.get('source', 'unknown')
            stats['sources'][source] = stats['sources'].get(source, 0) + 1
        
        # Calculate text statistics
        text_lengths = [len(item.get('text', '')) for item in dataset]
        stats['avg_text_length'] = np.mean(text_lengths) if text_lengths else 0
        stats['min_text_length'] = min(text_lengths) if text_lengths else 0
        stats['max_text_length'] = max(text_lengths) if text_lengths else 0
        
        # Estimate token count
        if self.tokenizer:
            total_tokens = 0
            for item in dataset[:100]:  # Sample for estimation
                tokens = self.tokenizer.encode(item.get('text', ''))
                total_tokens += len(tokens)
            stats['total_tokens'] = total_tokens * len(dataset) // 100
        
        return stats
    
    async def run_full_pipeline(self, sources: List[str] = None) -> Dataset:
        """Run the complete data pipeline"""
        logger.info("Starting full data pipeline...")
        
        start_time = time.time()
        
        # Create unified dataset
        dataset = await self.create_training_dataset(sources)
        
        # Get statistics
        stats = self.get_dataset_stats(dataset)
        logger.info(f"Dataset statistics: {stats}")
        
        # Save statistics
        stats_path = self.data_dir / "dataset_stats.json"
        with open(stats_path, 'w') as f:
            json.dump(stats, f, indent=2)
        
        end_time = time.time()
        logger.info(f"Pipeline completed in {end_time - start_time:.2f} seconds")
        
        return dataset

# Example usage
async def main():
    """Example usage of the data pipeline"""
    pipeline = DataPipeline()
    
    # Run full pipeline with all sources
    dataset = await pipeline.run_full_pipeline()
    
    # Create data loader for training
    data_loader = pipeline.create_data_loader(dataset, batch_size=4)
    
    # Example training loop
    for batch in data_loader:
        print(f"Batch size: {len(batch)}")
        break

if __name__ == "__main__":
    asyncio.run(main()) 