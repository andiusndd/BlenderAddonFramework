"""
Create End-User Addon from Framework

This script helps developers create a customized addon for end-users
by configuring metadata and selecting features.
"""

import os
import shutil
import json
import re
from pathlib import Path

def read_current_bl_info():
    """Read bl_info from current __init__.py"""
    init_file = Path(__file__).parent / "__init__.py"
    
    with open(init_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract bl_info using regex
    match = re.search(r'bl_info\s*=\s*\{([^}]+)\}', content, re.DOTALL)
    if not match:
        return None
    
    bl_info_str = '{' + match.group(1) + '}'
    
    # Parse it (simple approach)
    info = {}
    for line in bl_info_str.split('\n'):
        if ':' in line:
            key_val = line.split(':', 1)
            key = key_val[0].strip().strip('"').strip("'")
            val = key_val[1].strip().rstrip(',').strip('"').strip("'")
            
            # Handle version tuple
            if key == 'version':
                val = val.strip('()').replace(' ', '')
            
            info[key] = val
    
    return info

def create_addon():
    print("=" * 60)
    print("  Blender Addon Framework - Create End-User Product")
    print("=" * 60)
    print()
    
    # Run validation first
    from AUDIT.blender_validator import validate_before_build
    if not validate_before_build():
        print("❌ Validation failed! Please fix the issues above before building.")
        fix_anyway = input("Build anyway? (y/n, default=n): ").strip().lower()
        if fix_anyway != 'y':
            print("Build cancelled.")
            return
        print("⚠️  Building with validation errors...\n")
    
    # Read current bl_info
    current_info = read_current_bl_info()
    
    if current_info:
        print("Current addon info:")
        print(f"  Name: {current_info.get('name', 'N/A')}")
        print(f"  Author: {current_info.get('author', 'N/A')}")
        print(f"  Version: {current_info.get('version', 'N/A')}")
        print(f"  Description: {current_info.get('description', 'N/A')}")
        print(f"  Category: {current_info.get('category', 'N/A')}")
        print()
        
        use_current = input("Use current info? (y/n, default=y): ").strip().lower()
        if use_current != 'n':
            addon_name = current_info.get('name', 'My Blender Addon')
            author = current_info.get('author', 'Anonymous')
            description = current_info.get('description', 'Custom addon')
            category = current_info.get('category', '3D View')
            version = current_info.get('version', '1,0,0').replace(',', '.')
        else:
            # Ask for input
            addon_name = input("Addon Name (e.g., 'My Pro Tools'): ").strip()
            if not addon_name:
                addon_name = "My Blender Addon"
            
            author = input("Author Name: ").strip()
            if not author:
                author = "Anonymous"
            
            description = input("Description: ").strip()
            if not description:
                description = "Custom Blender addon built with Framework"
            
            category = input("Category (3D View/Mesh/UV/etc.): ").strip()
            if not category:
                category = "3D View"
            
            version = input("Version (e.g., 1.0.0): ").strip()
            if not version:
                version = "1.0.0"
    else:
        # Fallback to manual input
        print("Could not read current bl_info, please enter manually:")
        print()
        
        addon_name = input("Addon Name (e.g., 'My Pro Tools'): ").strip()
        if not addon_name:
            addon_name = "My Blender Addon"
        
        author = input("Author Name: ").strip()
        if not author:
            author = "Anonymous"
        
        description = input("Description: ").strip()
        if not description:
            description = "Custom Blender addon built with Framework"
        
        category = input("Category (3D View/Mesh/UV/etc.): ").strip()
        if not category:
            category = "3D View"
        
        version = input("Version (e.g., 1.0.0): ").strip()
        if not version:
            version = "1.0.0"
    
    # Parse version
    try:
        version_tuple = tuple(map(int, version.split('.')))
    except:
        version_tuple = (1, 0, 0)
    
    # Output directory name (safe filename)
    safe_name = addon_name.replace(" ", "").replace("-", "")
    output_dir = Path(f"../{safe_name}")
    
    print()
    print(f"Creating addon: {addon_name}")
    print(f"Output directory: {output_dir}")
    print()
    
    # Confirm
    confirm = input("Continue? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Cancelled.")
        return
    
    # Create output directory
    if output_dir.exists():
        print(f"Warning: {output_dir} already exists!")
        overwrite = input("Overwrite? (y/n): ").strip().lower()
        if overwrite != 'y':
            print("Cancelled.")
            return
        shutil.rmtree(output_dir)
    
    # Copy framework
    print("Copying framework files...")
    current_dir = Path(__file__).parent
    
    # Directories to copy
    dirs_to_copy = ['CORE', 'AUDIT', 'SYSTEM', 'FEATURE', 'modules', 'PRESETS', 'I18N']
    files_to_copy = ['__init__.py']
    
    output_dir.mkdir(parents=True)
    
    for dir_name in dirs_to_copy:
        src = current_dir / dir_name
        dst = output_dir / dir_name
        if src.exists():
            shutil.copytree(src, dst)
            print(f"  [OK] Copied {dir_name}/")
    
    for file_name in files_to_copy:
        src = current_dir / file_name
        dst = output_dir / file_name
        if src.exists():
            shutil.copy2(src, dst)
            print(f"  [OK] Copied {file_name}")
    
    # Update __init__.py with custom metadata
    print("Updating addon metadata...")
    init_file = output_dir / "__init__.py"
    
    with open(init_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace bl_info
    new_bl_info = f'''bl_info = {{
    "name": "{addon_name}",
    "author": "{author}",
    "version": {version_tuple},
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > {addon_name.split()[0]}",
    "description": "{description}",
    "category": "{category}",
}}'''
    
    # Find and replace bl_info
    import re
    content = re.sub(
        r'bl_info\s*=\s*\{[^}]+\}',
        new_bl_info,
        content,
        flags=re.DOTALL
    )
    
    with open(init_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  [OK] Updated metadata")
    
    # Create end-user README
    print("Creating end-user README...")
    readme_content = f"""# {addon_name}

**Version**: {version}  
**Author**: {author}

## Description

{description}

## Installation

1. Download the addon zip file
2. Open Blender
3. Go to Edit → Preferences → Add-ons
4. Click "Install..." button
5. Select the downloaded zip file
6. Enable the addon by checking the checkbox

## Usage

1. Open 3D View
2. Press `N` to open the sidebar
3. Look for the "{addon_name.split()[0]}" tab
4. Use the available tools

## Features

See the panels in the sidebar for available features.

## Support

For issues or questions, contact: {author}

## License

This addon is provided as-is.
"""
    
    with open(output_dir / "README.md", 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"  [OK] Created README.md")
    
    # Remove developer files
    print("Cleaning up developer files...")
    dev_files = ['CLI', 'DOCS', 'TESTS', 'build_release.py', 'TUTORIAL.md', 
                 'CHANGELOG.md', 'IMPORT_SAFETY.md', 'LICENSE']
    
    for item in dev_files:
        path = output_dir / item
        if path.exists():
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            print(f"  [OK] Removed {item}")
    
    # Remove example features if user wants
    print()
    print("Example features found:")
    modules_dir = output_dir / "modules"
    if modules_dir.exists():
        features = [d.name for d in modules_dir.iterdir() if d.is_dir() and not d.name.startswith('__')]
        for feat in features:
            print(f"  - {feat}")
        
        print()
        remove_examples = input("Remove example features? (y/n): ").strip().lower()
        if remove_examples == 'y':
            for feat in features:
                if feat.startswith('example_'):
                    feat_path = modules_dir / feat
                    shutil.rmtree(feat_path)
                    print(f"  [OK] Removed {feat}")
    
    # Create zip
    print()
    print("Creating distribution package...")
    
    zip_name = f"{safe_name}_v{version.replace('.', '_')}"
    zip_path = Path(f"../{zip_name}")
    
    shutil.make_archive(str(zip_path), 'zip', output_dir.parent, output_dir.name)
    
    print(f"  [OK] Created {zip_path}.zip")
    
    # Summary
    print()
    print("=" * 60)
    print("  SUCCESS!")
    print("=" * 60)
    print()
    print(f"Addon Name: {addon_name}")
    print(f"Version: {version}")
    print(f"Author: {author}")
    print()
    print(f"Source folder: {output_dir}")
    print(f"Distribution zip: {zip_path}.zip")
    print()
    print("Next steps:")
    print("1. Test the addon in Blender")
    print("2. Add your custom features to modules/")
    print("3. Rebuild the zip when ready")
    print("4. Distribute to end-users!")
    print()

if __name__ == "__main__":
    try:
        create_addon()
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
