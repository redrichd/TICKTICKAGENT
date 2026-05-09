import asyncio
import os
from ticktick_sdk import TickTickClient
from datetime import datetime

async def main():
    try:
        async with TickTickClient.from_settings() as client:
            # 抓取最近 7 天完成的任務，上限調高到 100
            completed_tasks = await client.get_completed_tasks(days=7, limit=100)
            
            if not completed_tasks:
                print("最近 7 天沒有完成的任務。")
            else:
                for task in completed_tasks:
                    comp_time = task.completed_time
                    if isinstance(comp_time, datetime):
                        comp_time_str = comp_time.strftime("%Y-%m-%d %H:%M:%S")
                    else:
                        comp_time_str = str(comp_time)
                    print(f"[{comp_time_str}] {task.title}")
                    
    except Exception as e:
        print(f"錯誤: {e}")

if __name__ == "__main__":
    asyncio.run(main())
