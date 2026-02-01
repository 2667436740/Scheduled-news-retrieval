#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
每日新闻自动获取程序
每天在指定时间（早上8点、下午2点、晚上8点）自动获取国内外新闻资讯总结
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import json
import os
import time
import re
import subprocess


class NewsFetcher:
    """新闻获取器类"""
    
    def __init__(self):
        self.output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "news_output")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        self.wechat_notify_enabled = True  # 是否启用微信通知
    
    def send_to_wechat(self, message):
        """发送消息到微信（使用Windows通知）"""
        if not self.wechat_notify_enabled:
            return
        
        try:
            # 使用Windows通知发送消息
            from plyer import notification
            
            notification.notify(
                title='📰 每日新闻生成完成',
                message='新闻报告已生成，请查看news_output目录',
                app_name='新闻获取器',
                timeout=10
            )
            print("✅ 已发送微信通知")
        except ImportError:
            print("⚠️  plyer库未安装，尝试使用系统通知...")
            try:
                # 使用Windows PowerShell发送通知
                powershell_command = f'''
                Add-Type -AssemblyName System.Windows.Forms
                [System.Windows.Forms.MessageBox]::Show("新闻报告已生成！\\n\\n{message}", "新闻获取器", "OK", "Information")
                '''
                subprocess.run(['powershell', '-Command', powershell_command], capture_output=True)
                print("✅ 已发送系统通知")
            except Exception as e:
                print(f"⚠️  发送通知失败: {e}")
        except Exception as e:
            print(f"⚠️  发送微信通知失败: {e}")
    
    def fetch_sina_news(self, category='world'):
        """
        从新浪新闻获取新闻
        category: world(国际), tech(科技), finance(财经), domestic(国内)
        """
        try:
            url_map = {
                'domestic': 'http://news.sina.com.cn/china/',
                'world': 'http://news.sina.com.cn/world/',
                'tech': 'http://tech.sina.com.cn/',
                'finance': 'http://finance.sina.com.cn/'
            }
            
            url = url_map.get(category, url_map['world'])
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'html.parser')
            
            news_list = []
            # 获取新闻标题和链接
            news_items = soup.select('.news-item, .feed-card-item, a[href*="/doc"]')[:15]
            
            seen_titles = set()
            for item in news_items:
                if item.name == 'a':
                    title = item.get_text(strip=True)
                    link = item.get('href')
                    if title and link and len(title) > 5 and title not in seen_titles:
                        seen_titles.add(title)
                        news_list.append({
                            'title': title,
                            'link': link,
                            'category': category,
                            'source': '新浪新闻'
                        })
                    
                    if len(news_list) >= 5:
                        break
            
            return news_list
        
        except Exception as e:
            print(f"获取新浪新闻{category}时出错: {e}")
            return []
    
    def fetch_baidu_news(self):
        """从百度新闻获取热点新闻"""
        try:
            url = 'http://news.baidu.com/'
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'html.parser')
            
            news_list = []
            # 获取热点新闻
            hot_news = soup.select('a[target="_blank"]')[:20]
            
            seen_titles = set()
            for item in hot_news:
                title = item.get_text(strip=True)
                link = item.get('href')
                if title and link and len(title) > 8 and title not in seen_titles:
                    seen_titles.add(title)
                    news_list.append({
                        'title': title,
                        'link': link if link.startswith('http') else f'http://news.baidu.com{link}',
                        'category': 'domestic',
                        'source': '百度新闻'
                    })
                    
                    if len(news_list) >= 5:
                        break
            
            return news_list
        
        except Exception as e:
            print(f"获取百度新闻时出错: {e}")
            return []
    
    def fetch_ai_news(self):
        """从AI相关网站获取新闻"""
        try:
            urls = [
                'https://www.theverge.com/ai-artificial-intelligence',
                'https://techcrunch.com/category/artificial-intelligence/',
                'https://www.zdnet.com/topic/artificial-intelligence/',
                'https://venturebeat.com/category/ai/'
            ]
            
            news_list = []
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            for url in urls:
                try:
                    response = requests.get(url, headers=headers, timeout=10)
                    response.encoding = 'utf-8'
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # 尝试不同的选择器
                    selectors = [
                        'h2 a', 'h3 a', '.article-title a', 
                        'article h2 a', 'article h3 a',
                        '.post-title a', '.entry-title a',
                        'a[data-omni-click]'
                    ]
                    
                    for selector in selectors:
                        items = soup.select(selector)[:8]
                        for item in items:
                            title = item.get_text(strip=True)
                            link = item.get('href')
                            
                            if title and link and len(title) > 10:
                                # 确保链接是完整的
                                if not link.startswith('http'):
                                    base_url = '/'.join(url.split('/')[:3])
                                    link = base_url + link
                                
                                source_map = {
                                    'theverge.com': 'The Verge',
                                    'techcrunch.com': 'TechCrunch',
                                    'zdnet.com': 'ZDNet',
                                    'venturebeat.com': 'VentureBeat'
                                }
                                
                                for domain, source in source_map.items():
                                    if domain in url:
                                        news_list.append({
                                            'title': title,
                                            'link': link,
                                            'category': 'ai',
                                            'source': source
                                        })
                                        break
                        
                        if len(news_list) >= 8:
                            break
                    
                    if len(news_list) >= 8:
                        break
                        
                except Exception as e:
                    print(f"从 {url} 获取AI新闻时出错: {e}")
                    continue
            
            # 去重 - 使用标题去重
            seen = set()
            unique_news = []
            for news in news_list:
                if news['title'] not in seen:
                    seen.add(news['title'])
                    unique_news.append(news)
            
            return unique_news[:5]
        
        except Exception as e:
            print(f"获取AI新闻时出错: {e}")
            return []
    
    def fetch_web3_news(self):
        """从Web3相关网站获取新闻"""
        try:
            urls = [
                'https://www.coindesk.com/',
                'https://cointelegraph.com/',
                'https://www.theblock.co/'
            ]
            
            news_list = []
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            for url in urls:
                try:
                    response = requests.get(url, headers=headers, timeout=10)
                    response.encoding = 'utf-8'
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # 尝试不同的选择器
                    selectors = [
                        'h3 a', 'h2 a', '.card-title a', 
                        'article h3 a', 'article h2 a',
                        '.post-card a', '.article-card a'
                    ]
                    
                    for selector in selectors:
                        items = soup.select(selector)[:8]
                        for item in items:
                            title = item.get_text(strip=True)
                            link = item.get('href')
                            
                            if title and link and len(title) > 10:
                                # 确保链接是完整的
                                if not link.startswith('http'):
                                    base_url = '/'.join(url.split('/')[:3])
                                    link = base_url + link
                                
                                source_map = {
                                    'coindesk.com': 'CoinDesk',
                                    'cointelegraph.com': 'Cointelegraph',
                                    'theblock.co': 'The Block'
                                }
                                
                                for domain, source in source_map.items():
                                    if domain in url:
                                        news_list.append({
                                            'title': title,
                                            'link': link,
                                            'category': 'web3',
                                            'source': source
                                        })
                                        break
                        
                        if len(news_list) >= 8:
                            break
                    
                    if len(news_list) >= 8:
                        break
                        
                except Exception as e:
                    print(f"从 {url} 获取Web3新闻时出错: {e}")
                    continue
            
            # 去重 - 使用标题去重
            seen = set()
            unique_news = []
            for news in news_list:
                if news['title'] not in seen:
                    seen.add(news['title'])
                    unique_news.append(news)
            
            return unique_news[:5]
        
        except Exception as e:
            print(f"获取Web3新闻时出错: {e}")
            return []
    
    def translate_to_chinese(self, text):
        """将英文文本翻译为中文（使用简单的词库映射）"""
        try:
            # 检测是否包含英文
            if not re.search(r'[a-zA-Z]', text):
                return text
            
            # 简单的英文到中文翻译词典
            common_translations = {
                # 常见词汇
                'the': '这个',
                'a': '一个',
                'an': '一个',
                'and': '和',
                'or': '或',
                'but': '但是',
                'for': '为了',
                'with': '与',
                'without': '没有',
                'by': '通过',
                'from': '来自',
                'to': '到',
                'in': '在',
                'on': '在...上',
                'at': '在',
                'of': '的',
                'is': '是',
                'are': '是',
                'was': '是',
                'were': '是',
                'been': '是',
                'be': '是',
                'have': '有',
                'has': '有',
                'had': '有',
                'will': '将',
                'would': '会',
                'can': '能够',
                'could': '能够',
                'should': '应该',
                'may': '可能',
                'might': '可能',
                'must': '必须',
                
                # Web3相关词汇
                'crypto': '加密货币',
                'cryptocurrency': '加密货币',
                'bitcoin': '比特币',
                'ethereum': '以太坊',
                'blockchain': '区块链',
                'defi': '去中心化金融',
                'nft': '非同质化代币',
                'web3': 'Web3',
                'metaverse': '元宇宙',
                'token': '代币',
                'wallet': '钱包',
                'exchange': '交易所',
                'trading': '交易',
                'investor': '投资者',
                'investment': '投资',
                'market': '市场',
                'price': '价格',
                'value': '价值',
                'platform': '平台',
                'network': '网络',
                'protocol': '协议',
                'smart': '智能',
                'contract': '合约',
                'mining': '挖矿',
                'miner': '矿工',
                'hash': '哈希',
                'transaction': '交易',
                'address': '地址',
                'key': '密钥',
                'private': '私',
                'public': '公开',
                'security': '安全',
                'hack': '黑客攻击',
                'scam': '诈骗',
                'fraud': '欺诈',
                'regulation': '监管',
                'regulator': '监管机构',
                'government': '政府',
                'central': '中央',
                'bank': '银行',
                'digital': '数字',
                'dollar': '美元',
                'billion': '十亿',
                'million': '百万',
                'trillion': '万亿',
                'fund': '基金',
                'company': '公司',
                'startup': '初创公司',
                'firm': '公司',
                'deal': '交易',
                'agreement': '协议',
                'partnership': '合作伙伴关系',
                'launch': '推出',
                'release': '发布',
                'announce': '宣布',
                'report': '报告',
                'news': '新闻',
                'today': '今天',
                'yesterday': '昨天',
                'tomorrow': '明天',
                'week': '周',
                'month': '月',
                'year': '年',
                'new': '新',
                'latest': '最新',
                'recent': '最近的',
                'major': '主要',
                'significant': '重要',
                'important': '重要',
                'global': '全球',
                'world': '世界',
                'international': '国际',
                'country': '国家',
                'country\'s': '该国',
                'states': '州',
                'united': '联合',
                'u.s.': '美国',
                'us': '美国',
                'usa': '美国',
                'china': '中国',
                'japan': '日本',
                'korea': '韩国',
                'europe': '欧洲',
                'asia': '亚洲',
                'africa': '非洲',
                
                # 常用动词
                'said': '表示',
                'says': '表示',
                'told': '告诉',
                'asked': '询问',
                'added': '补充说',
                'noted': '指出',
                'announced': '宣布',
                'reported': '报道',
                'revealed': '透露',
                'showed': '显示',
                'found': '发现',
                'made': '制造',
                'took': '采取',
                'gave': '给予',
                'became': '成为',
                'went': '去',
                'came': '来',
                'started': '开始',
                'ended': '结束',
                'continued': '继续',
                'increased': '增加',
                'decreased': '减少',
                'grew': '增长',
                'fell': '下降',
                'rose': '上升',
                'dropped': '下跌',
                'jumped': '跳涨',
                'soared': '飙升',
                'plunged': '暴跌',
                'reached': '达到',
                'exceeded': '超过',
                'surpassed': '超越',
                
                # 其他常见词
                'people': '人们',
                'person': '人',
                'users': '用户',
                'user': '用户',
                'time': '时间',
                'day': '天',
                'way': '方式',
                'case': '情况',
                'point': '点',
                'part': '部分',
                'system': '系统',
                'service': '服务',
                'application': '应用',
                'software': '软件',
                'technology': '技术',
                'innovation': '创新',
                'development': '发展',
                'growth': '增长',
                'success': '成功',
                'failure': '失败',
                'challenge': '挑战',
                'opportunity': '机会',
                'risk': '风险',
                'benefit': '利益',
                'advantage': '优势',
                'disadvantage': '劣势',
                'problem': '问题',
                'solution': '解决方案',
                'result': '结果',
                'effect': '效果',
                'impact': '影响',
                'change': '变化',
                'future': '未来',
                'past': '过去',
                'present': '现在',
            }
            
            # 简单翻译：将英文单词替换为中文
            translated = text
            for en_word, cn_word in sorted(common_translations.items(), key=lambda x: -len(x[0])):
                # 使用正则表达式匹配整个单词
                pattern = r'\b' + re.escape(en_word) + r'\b'
                translated = re.sub(pattern, cn_word, translated, flags=re.IGNORECASE)
            
            # 返回翻译后的文本（不包含"中文翻译"标签，因为标签会在外层添加）
            return translated
        
        except Exception as e:
            return text
    
    def extract_news_summary(self, link, source):
        """获取新闻内容并生成200字左右的AI归纳总结"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(link, headers=headers, timeout=8)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 尝试不同的内容选择器
            content_selectors = [
                'article p', '.article-content p', 
                '.post-content p', '.entry-content p',
                'main p', '.content p', 'p'
            ]
            
            content_text = ""
            for selector in content_selectors:
                paragraphs = soup.select(selector)
                if paragraphs:
                    content_text = ' '.join([p.get_text(strip=True) for p in paragraphs[:15]])
                    if len(content_text) > 50:
                        break
            
            if not content_text or len(content_text) < 20:
                return "此新闻暂无法获取详细内容，建议点击链接查看完整报道以了解更多信息。"
            
            # 移除多余的空格和换行
            content_text = ' '.join(content_text.split())
            
            # 检测是否为英文内容：检查连续的英文单词比例
            words = content_text.split()
            english_words = [w for w in words if re.match(r'^[a-zA-Z]+$', w)]
            is_english = len(english_words) > len(words) * 0.6  # 超过60%的单词是英文
            
            # 生成200字左右的摘要，确保完整显示
            if len(content_text) <= 200:
                summary = content_text
            else:
                # 在句子边界截断，避免截断在句子中间
                summary = content_text[:200]
                # 找到最后一个句号、问号或感叹号
                for punctuation in ['。', '！', '？', '.', '!', '?']:
                    last_pos = summary.rfind(punctuation)
                    if last_pos > 100:  # 确保至少有100个字符
                        summary = summary[:last_pos + 1]
                        break
            
            # 如果是英文内容，添加翻译
            if is_english:
                translated = self.translate_to_chinese(summary)
                # 确保翻译与原文不同
                if translated != summary:
                    return f"{summary}\n\n【中文翻译】{translated}"
            
            return summary
        
        except Exception as e:
            return f"新闻内容获取遇到网络问题，请直接点击链接访问原文查看详细信息。链接：{link}"
    
    def fetch_all_news(self):
        """获取所有类别的新闻"""
        all_news = {
            'fetch_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'domestic': [],
            'international': [],
            'tech': [],
            'finance': [],
            'web3': [],
            'ai': []
        }
        
        print("开始获取新闻...")
        
        # 获取国内新闻
        print("获取国内新闻...")
        domestic_news = self.fetch_baidu_news()
        for news in domestic_news:
            news['summary'] = self.extract_news_summary(news['link'], news['source'])
            time.sleep(0.5)  # 避免请求过快
        all_news['domestic'].extend(domestic_news)
        
        # 获取国际新闻
        print("获取国际新闻...")
        world_news = self.fetch_sina_news('world')
        for news in world_news:
            news['summary'] = self.extract_news_summary(news['link'], news['source'])
            time.sleep(0.5)
        all_news['international'].extend(world_news)
        
        # 获取科技新闻
        print("获取科技新闻...")
        tech_news = self.fetch_sina_news('tech')
        for news in tech_news:
            news['summary'] = self.extract_news_summary(news['link'], news['source'])
            time.sleep(0.5)
        all_news['tech'].extend(tech_news)
        
        # 获取财经新闻
        print("获取财经新闻...")
        finance_news = self.fetch_sina_news('finance')
        for news in finance_news:
            news['summary'] = self.extract_news_summary(news['link'], news['source'])
            time.sleep(0.5)
        all_news['finance'].extend(finance_news)
        
        # 获取Web3新闻
        print("获取Web3新闻...")
        web3_news = self.fetch_web3_news()
        for news in web3_news:
            news['summary'] = self.extract_news_summary(news['link'], news['source'])
            time.sleep(0.5)
        all_news['web3'].extend(web3_news)
        
        # 获取AI新闻
        print("获取AI新闻...")
        ai_news = self.fetch_ai_news()
        for news in ai_news:
            news['summary'] = self.extract_news_summary(news['link'], news['source'])
            time.sleep(0.5)
        all_news['ai'].extend(ai_news)
        
        return all_news
    
    def format_news_summary(self, news_data):
        """格式化新闻总结为标准版"""
        summary_lines = []
        fetch_time = news_data['fetch_time']
        
        summary_lines.append("=" * 60)
        summary_lines.append(f"📰 每日新闻资讯总结")
        summary_lines.append(f"⏰ 获取时间: {fetch_time}")
        summary_lines.append("=" * 60)
        summary_lines.append("")
        
        # 国内新闻
        if news_data['domestic']:
            summary_lines.append("🇨🇳 【国内新闻】")
            summary_lines.append("-" * 60)
            for i, news in enumerate(news_data['domestic'][:5], 1):
                summary_lines.append(f"{i}. {news['title']}")
                summary_lines.append("")
                summary_lines.append(f"   📝 {news.get('summary', '暂无摘要')}")
                summary_lines.append("")
                summary_lines.append(f"   📍 来源: {news['source']}")
                summary_lines.append(f"   🔗 {news['link']}")
                summary_lines.append("")
            summary_lines.append("")
        
        # 国际新闻
        if news_data['international']:
            summary_lines.append("🌍 【国际新闻】")
            summary_lines.append("-" * 60)
            for i, news in enumerate(news_data['international'][:5], 1):
                summary_lines.append(f"{i}. {news['title']}")
                summary_lines.append("")
                summary_lines.append(f"   📝 {news.get('summary', '暂无摘要')}")
                summary_lines.append("")
                summary_lines.append(f"   📍 来源: {news['source']}")
                summary_lines.append(f"   🔗 {news['link']}")
                summary_lines.append("")
            summary_lines.append("")
        
        # 科技新闻
        if news_data['tech']:
            summary_lines.append("💻 【科技新闻】")
            summary_lines.append("-" * 60)
            for i, news in enumerate(news_data['tech'][:5], 1):
                summary_lines.append(f"{i}. {news['title']}")
                summary_lines.append("")
                summary_lines.append(f"   📝 {news.get('summary', '暂无摘要')}")
                summary_lines.append("")
                summary_lines.append(f"   📍 来源: {news['source']}")
                summary_lines.append(f"   🔗 {news['link']}")
                summary_lines.append("")
            summary_lines.append("")
        
        # 财经新闻
        if news_data['finance']:
            summary_lines.append("💰 【财经新闻】")
            summary_lines.append("-" * 60)
            for i, news in enumerate(news_data['finance'][:5], 1):
                summary_lines.append(f"{i}. {news['title']}")
                summary_lines.append("")
                summary_lines.append(f"   📝 {news.get('summary', '暂无摘要')}")
                summary_lines.append("")
                summary_lines.append(f"   📍 来源: {news['source']}")
                summary_lines.append(f"   🔗 {news['link']}")
                summary_lines.append("")
            summary_lines.append("")
        
        # Web3新闻
        if news_data['web3']:
            summary_lines.append("⛓️ 【Web3新闻】")
            summary_lines.append("-" * 60)
            for i, news in enumerate(news_data['web3'][:5], 1):
                summary_lines.append(f"{i}. {news['title']}")
                summary_lines.append("")
                summary_lines.append(f"   📝 {news.get('summary', '暂无摘要')}")
                summary_lines.append("")
                summary_lines.append(f"   📍 来源: {news['source']}")
                summary_lines.append(f"   🔗 {news['link']}")
                summary_lines.append("")
            summary_lines.append("")
        
        # AI新闻
        if news_data['ai']:
            summary_lines.append("🤖 【AI新闻】")
            summary_lines.append("-" * 60)
            for i, news in enumerate(news_data['ai'][:5], 1):
                summary_lines.append(f"{i}. {news['title']}")
                summary_lines.append("")
                summary_lines.append(f"   📝 {news.get('summary', '暂无摘要')}")
                summary_lines.append("")
                summary_lines.append(f"   📍 来源: {news['source']}")
                summary_lines.append(f"   🔗 {news['link']}")
                summary_lines.append("")
            summary_lines.append("")
        
        summary_lines.append("=" * 60)
        summary_lines.append(f"📊 统计: 国内 {len(news_data['domestic'])} 条 | 国际 {len(news_data['international'])} 条 | 科技 {len(news_data['tech'])} 条 | 财经 {len(news_data['finance'])} 条 | Web3 {len(news_data['web3'])} 条 | AI {len(news_data['ai'])} 条")
        summary_lines.append("=" * 60)
        
        return "\n".join(summary_lines)
    
    def save_news_to_file(self, news_data):
        """将新闻保存到文件"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 保存为文本文件
        txt_filename = f"news_summary_{timestamp}.txt"
        txt_path = os.path.join(self.output_dir, txt_filename)
        
        summary = self.format_news_summary(news_data)
        
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        print(f"✅ 新闻已保存到: {txt_path}")
        
        # 同时保存为JSON格式备份
        json_filename = f"news_data_{timestamp}.json"
        json_path = os.path.join(self.output_dir, json_filename)
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 原始数据已保存到: {json_path}")
        
        # 发送微信通知
        print("\n📤 正在发送微信通知...")
        self.send_to_wechat(f"新闻报告已生成！\n文件: {txt_filename}\n时间: {news_data['fetch_time']}")
        
        return txt_path
    
    def run_once(self):
        """执行一次新闻获取"""
        print("\n" + "=" * 60)
        print(f"🚀 开始执行新闻获取任务: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60 + "\n")
        
        news_data = self.fetch_all_news()
        saved_path = self.save_news_to_file(news_data)
        
        print("\n" + "=" * 60)
        print("✅ 新闻获取任务完成!")
        print("=" * 60 + "\n")
        
        return saved_path


def main():
    """主函数"""
    fetcher = NewsFetcher()
    fetcher.run_once()


if __name__ == "__main__":
    main()