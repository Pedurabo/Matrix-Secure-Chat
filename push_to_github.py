#!/usr/bin/env python3
"""
GitHub Push Script - Push only essential files to repository
"""

import os
import subprocess
import shutil
from pathlib import Path

def create_clean_repository():
    """Create a clean repository with only essential files"""
    
    # Create clean directory
    clean_dir = Path("../neural-ai-clean")
    if clean_dir.exists():
        shutil.rmtree(clean_dir)
    clean_dir.mkdir()
    
    # Essential files and directories to copy
    essential_items = [
        "MAIN_APPLICATION.py",
        "main.js",
        "package.json",
        "README.md",
        "renderer/",
        "src/",
        "monitoring/",
        "teams/",
        "silos/",
        "algorithms/",
        "analysis/",
        "docs/",
        "infrastructure/",
        "interfaces/",
        "k8s/",
        "schemas/",
        "scripts/",
        "super_ai/",
        "cursor_aegis_extension/",
        "vscode_aegis_extension/",
        "demonstrations/",
        "dev/",
        "ops/",
        "public/",
        "reports/",
        "real_banking_analysis_export_20250804_162716/",
        "banking_tools_export_20250804_144613/",
        "banking_tools_export_20250804_144632/",
        "banking_tools_export_20250804_144634/",
        "banking_tools_export_20250804_182855/",
        "central_banking_export_20250804_175732/",
        "COMPLETE_WORKING_CODE_SUMMARY.md",
        "UPLOAD_STATUS_FINAL.md"
    ]
    
    print("📁 Copying essential files...")
    
    for item in essential_items:
        source = Path(item)
        if source.exists():
            dest = clean_dir / item
            if source.is_file():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest)
                print(f"  ✅ Copied: {item}")
            elif source.is_dir():
                shutil.copytree(source, dest, ignore=shutil.ignore_patterns(
                    '*.exe', '*.msi', '*.dmg', '*.deb', '*.rpm',
                    'node_modules', '__pycache__', '*.pyc', '*.pyo',
                    'dist', 'build', 'out', 'release',
                    '.git', '.git-rewrite', 'logs', 'backups', 'vendor'
                ))
                print(f"  ✅ Copied: {item}/")
    
    # Create .gitignore
    gitignore_content = """# Large executable files
dist/
*.exe
*.msi
*.dmg
*.deb
*.rpm

# Build artifacts
build/
out/
release/

# Node modules
node_modules/

# Python cache
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.so

# Logs
*.log
logs/

# Temporary files
*.tmp
*.temp
.DS_Store
Thumbs.db

# IDE files
.vscode/
.idea/
*.swp
*.swo

# Environment files
.env
.env.local
.env.production

# Backup files
*.bak
*.backup
"""
    
    with open(clean_dir / ".gitignore", "w") as f:
        f.write(gitignore_content)
    
    print("  ✅ Created: .gitignore")
    
    return clean_dir

def push_to_github(clean_dir):
    """Push the clean repository to GitHub"""
    
    os.chdir(clean_dir)
    
    print("\n🚀 Initializing git repository...")
    subprocess.run(["git", "init"], check=True)
    
    print("📝 Adding files to git...")
    subprocess.run(["git", "add", "."], check=True)
    
    print("💾 Committing files...")
    subprocess.run([
        "git", "commit", "-m", 
        "feat: Complete Neural Network AI - Enterprise Intelligence Platform v3.0.0"
    ], check=True)
    
    print("🔗 Adding remote repository...")
    subprocess.run([
        "git", "remote", "add", "origin", 
        "https://github.com/Pedurabo/https-github.com-Pedurabo-Neural-Network-AI-2.git"
    ], check=True)
    
    print("📤 Pushing to GitHub...")
    try:
        subprocess.run(["git", "push", "origin", "master", "--force"], check=True)
        print("✅ Successfully pushed to GitHub!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Push failed: {e}")
        return False

def main():
    """Main function"""
    print("🧠 Neural Network AI - GitHub Push Script")
    print("=" * 50)
    
    try:
        # Create clean repository
        clean_dir = create_clean_repository()
        
        # Push to GitHub
        success = push_to_github(clean_dir)
        
        if success:
            print("\n🎉 SUCCESS! Your code has been pushed to GitHub!")
            print(f"📁 Repository: https://github.com/Pedurabo/https-github.com-Pedurabo-Neural-Network-AI-2")
            print(f"📂 Clean directory: {clean_dir.absolute()}")
        else:
            print("\n❌ Push failed. Please check the error messages above.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main() 