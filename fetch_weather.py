# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime
import os

def fetch_hefei_weather():
    """抓取合肥当天天气并保存为CSV文件"""
    
    # 1. 请求目标网址
    url = "https://www.weather.com.cn/weather/101220101.shtml"
    # 添加一个常见的浏览器头，模拟浏览器访问，避免被一些简单的反爬机制拒绝
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        # 检查请求是否成功，200表示成功
        response.raise_for_status() 
        # 设置正确的编码，防止乱码
        response.encoding = 'utf-8'
    except requests.RequestException as e:
        print(f"网络请求失败: {e}")
        return

    # 2. 解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 3. 提取数据
    # 今天的天气在 ul.t 的第一个 li 中
    today_li = soup.select_one('ul.t li')

    if not today_li:
        print("未找到天气数据，页面结构可能已变化。")
        return

    # 天气状况：在 class='wea' 的 p 标签中，优先取 title 属性（内容更完整）
    weather_tag = today_li.find('p', class_='wea')
    if weather_tag:
        weather = weather_tag.get('title') or weather_tag.get_text()
    else:
        weather = '未知'

    # 温度：结构为 <p class="tem"><span>高温</span>/<i>低温℃</i></p>
    temp_tag = today_li.find('p', class_='tem')
    if temp_tag:
        high_span = temp_tag.find('span')
        low_i = temp_tag.find('i')
        high_temp = high_span.get_text().strip() + '℃' if high_span else ''
        low_temp = low_i.get_text().strip() if low_i else ''
        temperature = f"{high_temp}/{low_temp}"
    else:
        temperature = '未知'
        
    # 城市固定
    city = '合肥'
    
    # 获取今天的完整日期，用作文件名和CSV中的日期字段
    today_date_obj = datetime.now()
    # 用于文件命名，格式: YYYY-MM-DD
    file_date_str = today_date_obj.strftime('%Y-%m-%d') 
    # 用于CSV内容中的日期，格式: YYYY-MM-DD
    content_date_str = today_date_obj.strftime('%Y-%m-%d')
    
    # 4. 保存为CSV文件
    # 要保存的数据列表，每个元素是一个字典
    data_to_save = [{
        '城市': city,
        '日期': content_date_str,
        '天气': weather,
        '温度': temperature
    }]
    
    # 构建输出目录和文件名 (在当前脚本所在目录下创建一个 'output' 文件夹)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(current_dir, 'output')
    # 如果output文件夹不存在，则创建
    os.makedirs(output_dir, exist_ok=True)
    
    output_file = os.path.join(output_dir, f"{file_date_str}.csv")
    
    # 写入CSV文件
    try:
        with open(output_file, 'w', newline='', encoding='utf-8-sig') as csvfile:
            # 定义字段名（表头）
            fieldnames = ['城市', '日期', '天气', '温度']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()  # 写入表头
            writer.writerows(data_to_save)  # 写入数据
        print(f"天气信息抓取成功！文件已保存至: {output_file}")
        print(f"今日天气: {city}, {content_date_str}, {weather}, {temperature}")
    except IOError as e:
        print(f"写入CSV文件失败: {e}")

if __name__ == "__main__":
    fetch_hefei_weather()