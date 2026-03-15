# """Script to clean up database and assign register numbers"""
# import pickle
# import os
# import numpy as np

# DB_PATH = 'data/embeddings.pkl'  # Updated path

# def fix_database():
#     # Load existing database
#     if not os.path.exists(DB_PATH):
#         print("Database not found!")
#         return
    
#     with open(DB_PATH, 'rb') as f:
#         data = pickle.load(f)
    
#     print("Current Database:")
#     print(f"Names: {data['names']}")
#     print(f"Total entries: {len(data['names'])}")
    
#     # Add register_numbers if not present
#     if 'register_numbers' not in data:
#         data['register_numbers'] = [''] * len(data['names'])
    
#     # Find and consolidate Madhan entries
#     madhan_indices = []
#     madhan_embeddings = []
#     for i, name in enumerate(data['names']):
#         if 'madhan' in name.lower():
#             madhan_indices.append(i)
#             madhan_embeddings.append(data['embeddings'][i])
    
#     print(f"\nFound {len(madhan_indices)} Madhan entries at indices: {madhan_indices}")
    
#     # Create new cleaned data
#     new_names = []
#     new_embeddings = []
#     new_register_numbers = []
    
#     # Keep Madhan with averaged embedding
#     if madhan_embeddings:
#         # Average all Madhan embeddings for better recognition
#         avg_embedding = np.mean(madhan_embeddings, axis=0)
#         avg_embedding = avg_embedding / np.linalg.norm(avg_embedding)  # Normalize
#         new_names.append('Madhan')
#         new_embeddings.append(avg_embedding)
#         new_register_numbers.append('73772218127')
#         print("✓ Kept 1 Madhan entry with averaged embedding")
    
#     # Add other non-Madhan entries
#     for i, name in enumerate(data['names']):
#         if i not in madhan_indices:
#             new_names.append(name)
#             new_embeddings.append(data['embeddings'][i])
#             # Assign register number for Akash S
#             if 'aakash' in name.lower() or 'akash' in name.lower():
#                 new_register_numbers.append('73772218102')
#             else:
#                 new_register_numbers.append(data['register_numbers'][i])
    
#     # Update database
#     data['names'] = new_names
#     data['embeddings'] = new_embeddings
#     data['register_numbers'] = new_register_numbers
    
#     print("\nNew Database:")
#     print(f"Names: {data['names']}")
#     print(f"Register Numbers: {data['register_numbers']}")
#     print(f"Total entries: {len(data['names'])}")
    
#     # Save updated database
#     with open(DB_PATH, 'wb') as f:
#         pickle.dump(data, f)
    
#     print("\n✓ Database cleaned and saved!")

# if __name__ == '__main__':
#     fix_database()
