#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
定时任务调度器
每天在早上8点、下午2点、晚上8点自动执行新闻获取任务
"""

import time
from datetime import datetime, timedelta
from news_fetcher import NewsFetcher


class NewsScheduler:
    """新闻定时任务调度器"""
    
    def __init__(self, schedule_times=['08:00', '14:00', '20:00']):
        """
        初始化调度器
        schedule_times: 调度时间列表，格式为 'HH:MM'
        """
        self.schedule_times = schedule_times
        self.fetcher = NewsFetcher()
        print(f"🕐 调度器已启动，将在以下时间自动获取新闻: {', '.join(schedule_times)}")
    
    def should_run_now(self):
        """检查当前时间是否需要执行任务"""
        now = datetime.now()
        current_time = now.strftime('%H:%M')
        current_seconds = now.second
        
        # 检查是否在预定时间点（允许30秒误差）
        for schedule_time in self.schedule_times:
            if current_time == schedule_time and current_seconds < 30:
                return True
        
        return False
    
    def wait_until_next_schedule(self):
        """等待到下一个预定时间点"""
        now = datetime.now()
        current_time = now.strftime('%H:%M')
        
        # 找到下一个调度时间点
        next_times = []
        for schedule_time in self.schedule_times:
            schedule_dt = datetime.strptime(schedule_time, '%H:%M').replace(
                year=now.year, month=now.month, day=now.day
            )
            
            if schedule_dt < now:
                schedule_dt += timedelta(days=1)
            
            next_times.append(schedule_dt)
        
        next_run = min(next_times)
        wait_seconds = (next_run - now).total_seconds()
        
        wait_hours = int(wait_seconds // 3600)
        wait_minutes = int((wait_seconds % 3600) // 60)
        
        print(f"⏳ 下次运行时间: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⏰ 等待时间: {wait_hours}小时{wait_minutes}分钟")
        print(f"💡 提示: 按 Ctrl+C 可以停止程序\n")
        
        return wait_seconds
    
    def run_forever(self):
        """持续运行调度器"""
        print("\n" + "=" * 60)
        print("🔄 新闻定时调度器启动中...")
        print("=" * 60 + "\n")
        
        try:
            while True:
                if self.should_run_now():
                    print(f"\n🔔 到达预定时间，开始执行任务: {datetime.now().strftime('%H:%M:%S')}")
                    self.fetcher.run_once()
                    print("✅ 任务执行完成，等待60秒以避免重复执行...\n")
                    time.sleep(60)  # 等待60秒，避免在同一分钟重复执行
                else:
                    wait_seconds = self.wait_until_next_schedule()
                    time.sleep(wait_seconds)
        
        except KeyboardInterrupt:
            print("\n\n⚠️  用户中断，调度器已停止")
            print("👋 再见！")
        except Exception as e:
            print(f"\n❌ 调度器运行出错: {e}")
            raise


def main():
    """主函数"""
    # 配置调度时间：早上8点、下午2点、晚上8点
    schedule_times = ['08:00', '14:00', '20:00']
    
    scheduler = NewsScheduler(schedule_times)
    scheduler.run_forever()


if __name__ == "__main__":
    main()