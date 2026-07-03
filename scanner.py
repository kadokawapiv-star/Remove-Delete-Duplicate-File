import os
import hashlib
from collections import defaultdict

def get_file_hash(filepath, chunk_size=8192):
    """Calculate SHA-256 hash of a file."""
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
    except Exception as e:
        print(f"Error hashing {filepath}: {e}")
        return None
    return hasher.hexdigest()

def find_duplicates(directory, 
                    use_name_match=False, name_chars=5,
                    use_size_match=False, size_tolerance_bytes=0,
                    use_hash_match=False):
    """
    Scans the directory for duplicate files based on selected filters.
    Returns a list of lists, where each sublist contains paths of duplicate files.
    """
    if not os.path.isdir(directory):
        return []

    # Collect all files
    all_files = []
    for root, _, files in os.walk(directory):
        for filename in files:
            # Skip hidden files and macOS specific metadata
            if filename.startswith('.') or filename == '.DS_Store':
                continue
            
            filepath = os.path.join(root, filename)
            try:
                # Get file stats
                stat = os.stat(filepath)
                size = stat.st_size
                all_files.append({
                    'path': filepath,
                    'name': filename,
                    'size': size
                })
            except Exception as e:
                print(f"Error reading {filepath}: {e}")
                
    if not all_files:
        return []

    candidates = []

    if use_size_match:
        # Sort by size to limit comparisons
        all_files.sort(key=lambda x: x['size'])
        
        # Greedy clustering for size tolerance
        visited = set()
        for i in range(len(all_files)):
            if i in visited:
                continue
            
            cluster = [all_files[i]]
            visited.add(i)
            
            for j in range(i + 1, len(all_files)):
                if j in visited:
                    continue
                    
                if all_files[j]['size'] - all_files[i]['size'] <= size_tolerance_bytes:
                    # Within tolerance, check name if needed
                    if not use_name_match or (all_files[i]['name'][:name_chars].lower() == all_files[j]['name'][:name_chars].lower()):
                        cluster.append(all_files[j])
                        visited.add(j)
                else:
                    break # sorted by size, so subsequent files will also be out of tolerance
                    
            if len(cluster) > 1:
                candidates.append(cluster)
                
    elif use_name_match:
        # Group exactly by name prefix since size is not considered
        prefix_groups = defaultdict(list)
        for f in all_files:
            prefix = f['name'][:name_chars].lower()
            prefix_groups[prefix].append(f)
        
        candidates = [group for group in prefix_groups.values() if len(group) > 1]
    else:
        # Fallback if no filters are selected but function is called
        return []

    # Refine candidates with Hash if enabled
    final_duplicates = []
    for cluster in candidates:
        if len(cluster) < 2:
            continue
            
        if use_hash_match:
            hash_groups = defaultdict(list)
            for f in cluster:
                h = get_file_hash(f['path'])
                if h:
                    hash_groups[h].append(f['path'])
            
            for h, paths in hash_groups.items():
                if len(paths) > 1:
                    final_duplicates.append(paths)
        else:
            final_duplicates.append([f['path'] for f in cluster])

    return final_duplicates
