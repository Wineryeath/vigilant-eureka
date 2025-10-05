#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户操作监控程序
监控键盘、鼠标活动并记录用户的所有操作
"""

import time
import json
import threading
from datetime import datetime
from pynput import keyboard, mouse
from pynput.keyboard import Key, Listener as KeyboardListener
from pynput.mouse import Listener as MouseListener, Button
import tkinter as tk
from tkinter import ttk, scrolledtext
import os
import sys

class UserActivityMonitor:
    def __init__(self):
        self.is_monitoring = False
        self.log_file = "user_activity.log"
        self.config_file = "config.json"
        self.activity_log = []
        self.start_time = None
        
        # 加载配置
        self.load_config()
        
        # 创建GUI
        self.setup_gui()
        
    def load_config(self):
        """加载配置文件"""
        default_config = {
            "log_file": "user_activity.log",
            "max_log_entries": 10000,
            "auto_save_interval": 60,  # 秒
            "monitor_keyboard": True,
            "monitor_mouse": True,
            "log_mouse_moves": False,
            "log_key_presses": True,
            "log_mouse_clicks": True
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            except:
                self.config = default_config
        else:
            self.config = default_config
            self.save_config()
    
    def save_config(self):
        """保存配置文件"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    
    def setup_gui(self):
        """设置图形用户界面"""
        self.root = tk.Tk()
        self.root.title("用户操作监控程序")
        self.root.geometry("800x600")
        
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 控制按钮框架
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 开始/停止监控按钮
        self.monitor_button = ttk.Button(control_frame, text="开始监控", command=self.toggle_monitoring)
        self.monitor_button.grid(row=0, column=0, padx=(0, 10))
        
        # 清空日志按钮
        self.clear_button = ttk.Button(control_frame, text="清空日志", command=self.clear_log)
        self.clear_button.grid(row=0, column=1, padx=(0, 10))
        
        # 保存日志按钮
        self.save_button = ttk.Button(control_frame, text="保存日志", command=self.save_log)
        self.save_button.grid(row=0, column=2, padx=(0, 10))
        
        # 状态标签
        self.status_label = ttk.Label(control_frame, text="状态: 未监控")
        self.status_label.grid(row=0, column=3, padx=(20, 0))
        
        # 统计信息框架
        stats_frame = ttk.LabelFrame(main_frame, text="统计信息", padding="5")
        stats_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.stats_text = tk.Text(stats_frame, height=3, width=80)
        self.stats_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # 日志显示框架
        log_frame = ttk.LabelFrame(main_frame, text="操作日志", padding="5")
        log_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 创建滚动文本框
        self.log_text = scrolledtext.ScrolledText(log_frame, height=20, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # 初始化统计信息
        self.update_stats()
    
    def log_activity(self, activity_type, details):
        """记录用户活动"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        log_entry = {
            "timestamp": timestamp,
            "type": activity_type,
            "details": details
        }
        
        self.activity_log.append(log_entry)
        
        # 限制日志条目数量
        if len(self.activity_log) > self.config["max_log_entries"]:
            self.activity_log = self.activity_log[-self.config["max_log_entries"]:]
        
        # 更新GUI
        self.root.after(0, self.update_log_display)
        self.root.after(0, self.update_stats)
    
    def update_log_display(self):
        """更新日志显示"""
        self.log_text.delete(1.0, tk.END)
        for entry in self.activity_log[-100:]:  # 只显示最近100条
            log_line = f"[{entry['timestamp']}] {entry['type']}: {entry['details']}\n"
            self.log_text.insert(tk.END, log_line)
        self.log_text.see(tk.END)
    
    def update_stats(self):
        """更新统计信息"""
        if not self.activity_log:
            stats = "暂无活动记录"
        else:
            total_activities = len(self.activity_log)
            keyboard_activities = len([a for a in self.activity_log if a['type'] == '键盘'])
            mouse_activities = len([a for a in self.activity_log if a['type'] == '鼠标'])
            
            if self.start_time:
                duration = time.time() - self.start_time
                stats = f"总活动数: {total_activities} | 键盘活动: {keyboard_activities} | 鼠标活动: {mouse_activities} | 监控时长: {duration:.1f}秒"
            else:
                stats = f"总活动数: {total_activities} | 键盘活动: {keyboard_activities} | 鼠标活动: {mouse_activities}"
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats)
    
    def on_key_press(self, key):
        """键盘按下事件处理"""
        if not self.is_monitoring:
            return
        
        try:
            key_name = key.char if hasattr(key, 'char') and key.char else str(key)
        except AttributeError:
            key_name = str(key)
        
        self.log_activity("键盘", f"按下: {key_name}")
    
    def on_key_release(self, key):
        """键盘释放事件处理"""
        if not self.is_monitoring:
            return
        
        try:
            key_name = key.char if hasattr(key, 'char') and key.char else str(key)
        except AttributeError:
            key_name = str(key)
        
        self.log_activity("键盘", f"释放: {key_name}")
    
    def on_mouse_click(self, x, y, button, pressed):
        """鼠标点击事件处理"""
        if not self.is_monitoring:
            return
        
        action = "按下" if pressed else "释放"
        button_name = str(button).split('.')[-1]
        self.log_activity("鼠标", f"{action} {button_name} 在位置 ({x}, {y})")
    
    def on_mouse_move(self, x, y):
        """鼠标移动事件处理"""
        if not self.is_monitoring or not self.config["log_mouse_moves"]:
            return
        
        self.log_activity("鼠标", f"移动到位置 ({x}, {y})")
    
    def on_mouse_scroll(self, x, y, dx, dy):
        """鼠标滚轮事件处理"""
        if not self.is_monitoring:
            return
        
        direction = "向上" if dy > 0 else "向下"
        self.log_activity("鼠标", f"滚轮{direction} 在位置 ({x}, {y})")
    
    def start_monitoring(self):
        """开始监控"""
        if self.is_monitoring:
            return
        
        self.is_monitoring = True
        self.start_time = time.time()
        
        # 启动键盘监听器
        if self.config["monitor_keyboard"]:
            self.keyboard_listener = KeyboardListener(
                on_press=self.on_key_press,
                on_release=self.on_key_release
            )
            self.keyboard_listener.start()
        
        # 启动鼠标监听器
        if self.config["monitor_mouse"]:
            self.mouse_listener = MouseListener(
                on_click=self.on_mouse_click,
                on_move=self.on_mouse_move,
                on_scroll=self.on_mouse_scroll
            )
            self.mouse_listener.start()
        
        self.monitor_button.config(text="停止监控")
        self.status_label.config(text="状态: 监控中")
        
        self.log_activity("系统", "开始监控用户操作")
    
    def stop_monitoring(self):
        """停止监控"""
        if not self.is_monitoring:
            return
        
        self.is_monitoring = False
        
        # 停止监听器
        if hasattr(self, 'keyboard_listener'):
            self.keyboard_listener.stop()
        if hasattr(self, 'mouse_listener'):
            self.mouse_listener.stop()
        
        self.monitor_button.config(text="开始监控")
        self.status_label.config(text="状态: 已停止")
        
        self.log_activity("系统", "停止监控用户操作")
    
    def toggle_monitoring(self):
        """切换监控状态"""
        if self.is_monitoring:
            self.stop_monitoring()
        else:
            self.start_monitoring()
    
    def clear_log(self):
        """清空日志"""
        self.activity_log = []
        self.update_log_display()
        self.update_stats()
    
    def save_log(self):
        """保存日志到文件"""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                for entry in self.activity_log:
                    f.write(f"[{entry['timestamp']}] {entry['type']}: {entry['details']}\n")
            
            self.log_activity("系统", f"日志已保存到 {self.log_file}")
        except Exception as e:
            self.log_activity("系统", f"保存日志失败: {str(e)}")
    
    def run(self):
        """运行程序"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.stop_monitoring()
            sys.exit(0)

def main():
    """主函数"""
    print("启动用户操作监控程序...")
    monitor = UserActivityMonitor()
    monitor.run()

if __name__ == "__main__":
    main()
