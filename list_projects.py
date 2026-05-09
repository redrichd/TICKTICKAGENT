import asyncio
from ticktick_sdk import TickTickClient
from collections import defaultdict

async def main():
    try:
        async with TickTickClient.from_settings() as client:
            projects = await client.get_all_projects()
            folders = await client.get_all_folders()
            
            # Map projects to folders
            folder_map = {f.id: f.name for f in folders}
            projects_by_folder = defaultdict(list)
            
            # Root projects (no folder)
            root_projects = []
            
            for p in projects:
                if p.group_id and p.group_id in folder_map:
                    projects_by_folder[p.group_id].append(p)
                else:
                    root_projects.append(p)
            
            print("=== TICKTICK LIST STRUCTURE (MECE ANALYSIS PREP) ===\n")
            
            for f_id, f_name in folder_map.items():
                print(f"📁 FOLDER: {f_name}")
                for p in projects_by_folder[f_id]:
                    print(f"  - 📝 {p.name}")
                print()
            
            print("📁 ROOT PROJECTS (No Folder):")
            for p in root_projects:
                print(f"  - 📝 {p.name}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
