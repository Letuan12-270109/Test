import random,json,pycurl,json,time,base64,subprocess,os,platform,requests,re,string,uuid,traceback
from pystyle import Colors, Colorate,Col
from io import BytesIO
from urllib.parse import urlencode
from typing import Optional, Dict, Any, Union
from datetime import datetime 
from colorama import init,Fore
# ================= ANSI + BOX SYSTEM =================
import shutil
import re

RESET   = "\033[0m"
ORANGE  = "\033[38;5;208m"
GREEN   = "\033[92m"
CYAN    = "\033[96m"
MAGENTA = "\033[95m"
RED     = "\033[91m"

ANSI_RE = re.compile(r'\x1b\[[0-9;]*m')

def visible_len(s):
    return len(ANSI_RE.sub('', str(s)))

def center_ansi(s, width):
    s = str(s)
    pad = max(0, width - visible_len(s))
    left = pad // 2
    right = pad - left
    return (" " * left) + s + (" " * right)

WIDTH = min(shutil.get_terminal_size((120, 20)).columns, 120)
INNER = WIDTH - 2
LEFT  = INNER // 2
RIGHT = INNER - LEFT - 1

def pad(txt, width):
    txt = str(txt)
    vlen = visible_len(txt)
    if vlen >= width:
        return txt
    return txt + " " * (width - vlen)

def box_top():
    print(f"{ORANGE}┌{'─'*INNER}┐{RESET}")

def box_mid_full():
    print(f"{ORANGE}├{'─'*INNER}┤{RESET}")

def box_mid_split():
    print(f"{ORANGE}├{'─'*LEFT}{MAGENTA}┼{ORANGE}{'─'*RIGHT}┤{RESET}")

def box_bottom():
    print(f"{ORANGE}└{'─'*INNER}┘{RESET}")

def box_row(left, right, lc=GREEN, rc=CYAN):
    print(
        f"{ORANGE}│"
        f"{lc}{pad(left, LEFT)}"
        f"{MAGENTA}│"
        f"{rc}{pad(right, RIGHT)}"
        f"{ORANGE}│{RESET}"
    )

# ================= CLEAR SCREEN =================
def clear_screen():
    # ANSI clear, không dùng os, không phá termux
    print("\033[2J\033[H", end="")

# ================= STATUS BOX =================
def show_status_box(d, title="TRẠNG THÁI TOOL"):
    box_top()
    print(f"{ORANGE}│{GREEN}{center_ansi(title, INNER)}{ORANGE}│{RESET}")
    box_mid_split()

    box_row(
        f"Số dư ban đầu : {d.get('balance', 0)}",
        f"Số proxy : {d.get('proxy', 0)}"
    )
    box_row(
        f"Loại nhiệm vụ : {d.get('task', 'N/A')}",
        f"Đổi acc sau : {d.get('change_acc', 0)} job"
    )
    box_row(
        f"Cookie ban đầu : {d.get('cookie_total', 0)}",
        f"Delay : {d.get('delay', 'N/A')}"
    )

    box_mid_split()

    box_row(
        f"Tiền nhận : {d.get('earned', 0)}₫",
        f"Cookie block : {d.get('cookie_block', 0)}",
        GREEN, RED
    )
    box_row(
        f"Số job đã làm : {d.get('job_done', 0)}",
        f"Job block : {d.get('job_block', 0)}",
        GREEN, RED
    )
    box_row(
        f"Cookie live : {d.get('cookie_live', 0)}",
        "",
    GREEN, GREEN
    )

    box_mid_full()

    print(f"{ORANGE}│{GREEN}{pad('Khai báo FB: thành công', INNER)}{ORANGE}│{RESET}")
    print(f"{ORANGE}│{GREEN}{pad('Đăng nhập: ' + d.get('user', 'UNKNOWN'), INNER)}{ORANGE}│{RESET}")

    box_bottom()

# ================= VÍ DỤ CÁCH DÙNG =================
# Khởi tạo status (đặt trong main)
"""
status = {
    'balance': sodu_bandau,
    'proxy': proxy_count,
    'task': 'BUMX',
    'change_acc': doi_sau,     # đổi acc sau X job
    'cookie_total': cookie_total,
    'delay': delay,
    'earned': 0,               # 💰 tổng tiền
    'cookie_block': 0,
    'job_block': 0,
    'cookie_live': cookie_live,
    'cycle': 1,
    'user': 'BUMX USER'
}

clear_screen()
show_status_box(status)

# Sau mỗi job thành công:
if bumx.submit_job(json_job):
    status['earned'] += 20   # hoặc tiền lấy từ response
    clear_screen()
    show_status_box(status)

# Đổi acc sau X job:
job_counter += 1
if job_counter >= doi_sau:
    job_counter = 0
    status['cycle'] += 1
    doi_acc()
    clear_screen()
    show_status_box(status)
"""

def redraw_ui(d):
    clear_screen()
    banner()
    show_status_box(d)

def gradient_tutu(text):
    def rgb_to_ansi(r, g, b):
        return f"\033[38;2;{r};{g};{b}m"

    # Thứ tự mới: Magenta → Cyan → Yellow
    start_color = (255, 0, 255)    # Magenta
    mid_color   = (0, 255, 255)    # Cyan
    end_color   = (255, 255, 0)    # Yellow

    steps = len(text)
    result = ""

    for i, char in enumerate(text):
        t = i / (steps - 1 if steps > 1 else 1)

        if t < 0.5:
            t2 = t / 0.5
            r = int(start_color[0] + (mid_color[0] - start_color[0]) * t2)
            g = int(start_color[1] + (mid_color[1] - start_color[1]) * t2)
            b = int(start_color[2] + (mid_color[2] - start_color[2]) * t2)
        else:
            t2 = (t - 0.5) / 0.5
            r = int(mid_color[0] + (end_color[0] - mid_color[0]) * t2)
            g = int(mid_color[1] + (end_color[1] - mid_color[1]) * t2)
            b = int(mid_color[2] + (end_color[2] - mid_color[2]) * t2)

        result += rgb_to_ansi(r, g, b) + char

    return result + "\033[0m"

def decode_base64(encoded_str):
	decoded_bytes = base64.b64decode(encoded_str)
	decoded_str = decoded_bytes.decode('utf-8')
	return decoded_str

def encode_to_base64(_data):
	byte_representation = _data.encode('utf-8')
	base64_bytes = base64.b64encode(byte_representation)
	base64_string = base64_bytes.decode('utf-8')
	return base64_string
def get_id(link):
	data = {
		'link': link,
	}
	try:
		response = requests.post('https://id.traodoisub.com/api.php',data=data).json()
		if response['success']==200:
			return response['id']
		return None
	except:
		return None
def to_requests_proxies(proxy_str: str | None) -> dict | None:
	if not proxy_str:
		return None
	p = proxy_str.strip().split(':')
	# Hỗ trợ cả 2 dạng: user:pass:host:port hoặc host:port:user:pass
	if len(p) == 4:
		try:
			host, port, user, past = p
			int(port)
		except ValueError:
			user, past, host, port = p
		return {
			'http':  f'http://{user}:{past}@{host}:{port}',
			'https': f'http://{user}:{past}@{host}:{port}',
		}
	# Dạng host:port
	if len(p) == 2:
		host, port = p
		return {
			'http':  f'http://{host}:{port}',
			'https': f'http://{host}:{port}',
		}
	return None

def thanhngang(n=60):
    print("─" * n)

def check_proxy_fast(proxy_str: str) -> bool:
	try:
		_sess = requests.Session()
		r = _sess.get(
			'http://www.google.com/generate_204',
			proxies=to_requests_proxies(proxy_str),
			timeout=6
		)
		return r.status_code in (204, 200)
	except Exception:
		return False

def check_proxy(proxy):
	session = requests.Session()
	response = session.post('https://kiemtraip.vn/check-proxy',data={'option': 'checkCountry', 'changeTimeout': '5000', 'changeUrl': 'http://www.google.com', 'proxies': str(proxy)}).text
	if '<span class="text-success copy">' in response:
		ip = response.split('<span class="text-success copy">')[1].split()[0].split('</span>')[0]
		return {'status': "success", 'ip': ip}
	else:
		return {'status': "error", 'ip': None}
def prints(*args, **kwargs):
	r, g, b = 255, 255, 255
	text = "text"
	end = "\n"
	if len(args) == 1:
		text = args[0]
	elif len(args) >= 3:
		r, g, b = args[0], args[1], args[2]
		if len(args) >= 4:
			text = args[3]
	if "text" in kwargs:
		text = kwargs["text"]
	if "end" in kwargs:
		end = kwargs["end"]
	print(f"\033[38;2;{r};{g};{b}m{text}\033[0m", end=end)
def clear_screen():
	os.system('cls' if platform.system() == "Windows" else 'clear')
	
def banner():
    os.system('cls' if os.name == 'nt' else 'clear')    
    RESET = "\033[0m"
    BOLD  = "\033[1m"

    C1 = "\033[38;5;51m"
    C2 = "\033[38;5;75m"
    C3 = "\033[38;5;99m"
    C4 = "\033[38;5;129m"
    C5 = "\033[38;5;196m"

    logo = f"""{BOLD}
{C1}████████╗██╗          ████████╗ ██████╗  ██████╗ ██╗
{C2}╚══██╔══╝██║          ╚══██╔══╝██╔═══██╗██╔═══██╗██║
{C3}   ██║   ██║             ██║   ██║   ██║██║   ██║██║
{C4}   ██║   ██║             ██║   ██║   ██║██║   ██║██║
{C5}   ██║   ███████╗        ██║   ╚██████╔╝╚██████╔╝███████╗
{C5}   ╚═╝   ╚══════╝        ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝{RESET}"""
    print(logo)
    thanhngang(65)
    print(gradient_tutu("[</>] CHÚC ANH EM CHẠY TOOL VUI VẺ KIẾM NHIỀU"))
    print(gradient_tutu("[</>] BOX ZALO : https://zalo.me/g/buxmoo796"))
    print(gradient_tutu("[</>] ZALO CÁ NHÂN : 0352816362"))
    print(gradient_tutu("[</>] WEBSITE FB CỔ SCAN : https://betammo.site/client/home"))
    thanhngang(65)	
	
class BUMX:
    def __init__(self, authorization: str, proxy=None):
        try:
            if proxy:
                if check_proxy_fast(proxy):
                    self.proxy = to_requests_proxies(proxy)
                    print("Proxy OK ")
                else:
                    print("Proxy DIE → không dùng proxy")
                    self.proxy = None
            else:
                self.proxy = None

            self.authorization = authorization
            self.base_url = "https://api-v2.bumx.vn/api"
            self.session = requests.Session()
            self.default_headers = {
                'User-Agent': 'Dart/3.3 (dart:io)',
                'Content-Type': 'application/json',
                'lang': 'vi',
                'version': '37',
                'origin': 'app',
                'authorization': self.authorization
            }
            self.list_type_job = {'like_facebook', 'like_poster', 'review_facebook'}
        except Exception as e:
            print(Fore.RED + f'Lỗi khi khởi tạo: {e}')

    def get_wallet_balance(self, timeout: int = 10) -> str:
        try:
            response = self.session.get(
                f'{self.base_url}/business/wallet',
                headers=self.default_headers,
                timeout=timeout,
                proxies=self.proxy
            )
            data = response.json()
            if 'message' in data:
                return data['message']
            else:
                return str(data.get('data', {}).get('balance', 'N/A'))
        except Exception as e:
            return f"Error: {e}"

    def connect_account_fb(self, ID_FB):
        json_data = {'link': f'https://www.facebook.com/profile.php?id={str(ID_FB)}'}
        try:
            response = self.session.post(
                'https://api-v2.bumx.vn/api/account-facebook/connect-link',
                headers=self.default_headers,
                json=json_data,
                timeout=10,
                proxies=self.proxy
            ).json()
            print(Fore.YELLOW + f"Khai báo: {response.get('message', 'No msg')}")
        except Exception as e:
            print(Fore.RED + f'Lỗi khi khai báo tài khoản FB: {e}')

    def reload(self, type_job):
        json_data = {'type': type_job}
        try:
            response = self.session.post(
                'https://api-v2.bumx.vn/api/buff/get-new-mission',
                headers=self.default_headers,
                json=json_data,
                timeout=10,
                proxies=self.proxy
            ).json()

            if 'đã hết nhiệm vụ' in str(response):
                return {'sonv': 0, 'cmt': False, 'hetnv': True}
            elif 'Bạn cần làm job comment' in str(response):
                return {'sonv': 0, 'cmt': True, 'hetnv': False}
            else:
                if 'Bạn có nhiều nhiệm vụ chưa làm xong' in str(response):
                    return {'sonv': 0, 'cmt': False, 'hetnv': False}
                else:
                    return {'sonv': len(response['data']), 'cmt': False, 'hetnv': False}
        except Exception as e:
            print(Fore.RED + f'Lỗi khi lấy nhiệm vụ: {e}')
            return {'sonv': 0, 'cmt': False, 'hetnv': False}

    def get_job_auto(self, type_job):
        res = self.reload(type_job)
        if res.get('hetnv', False):
            print(Fore.YELLOW + f'Đã hết nv {type_job}')
        elif res.get('cmt', False):
            print(Fore.YELLOW + f'Bạn cần làm thêm nv cmt trước khi tiếp tục')
            return self.get_job_auto('like_poster')
        else:
            print(Fore.GREEN + f"Lấy được {res.get('sonv', 0)} nhiệm vụ")

    def show_job(self):
        params = {'is_from_mobile': 'true'}
        try:
            response = self.session.get(
                'https://api-v2.bumx.vn/api/buff/mission',
                headers=self.default_headers,
                params=params,
                timeout=10,
                proxies=self.proxy
            ).json()
            if response.get('success', False) and response.get('count', 0) > 0:
                return response.get('data', [])
        except Exception as e:
            print(Fore.RED + f'Lỗi khi hiển thị nv: {e}')

    def show_single_job(self, job):
        try:
            json_data = {'buff_id': job['buff_id']}
            response = self.session.post(
                'https://api-v2.bumx.vn/api/buff/load-mission',
                headers=self.default_headers,
                json=json_data,
                timeout=10,
                proxies=self.proxy
            ).json()

            if job.get('type') == 'like_poster':
                if 'Nhiệm vụ này đã đủ số lượng' in str(response):
                    return {'vaild_job': False, 'type_reaction': '', 'data': '', 'comment_id': '', 'link_job': ''}
                else:
                    return {
                        'vaild_job': True,
                        'type_reaction': '',
                        'data': response['data'],
                        'comment_id': response['comment_id'],
                        'link_job': 'https://www.facebook.com/' + response['object_id']
                    }

            elif job.get('type') == 'like_facebook':
                if 'Nhiệm vụ này đã đủ số lượng' in str(response):
                    return {'vaild_job': False, 'type_reaction': '', 'data': '', 'comment_id': '', 'link_job': ''}
                else:
                    react_type = 'LIKE'
                    icon = response.get('icon', '').lower()
                    if 'love' in icon or 'thuongthuong' in icon:
                        react_type = 'LOVE'
                    elif 'care' in icon:
                        react_type = 'CARE'
                    elif 'wow' in icon:
                        react_type = 'WOW'
                    elif 'sad' in icon:
                        react_type = 'SAD'
                    elif 'angry' in icon:
                        react_type = 'ANGRY'
                    elif 'haha' in icon:
                        react_type = 'HAHA'

                    return {
                        'vaild_job': True,
                        'link_job': 'https://www.facebook.com/' + response['object_id'],
                        'type_reaction': react_type,
                        'data': '',
                        'comment_id': ''
                    }

        except Exception as e:
            print(Fore.RED + f'Lỗi khi hiển thị nv: {e}')
            
        return {
            'vaild_job': False,
            'type_reaction': '',
            'data': '',
            'comment_id': '',
            'link_job': ''
        }            
            

    def format_json_job(self, job, res_load_job):
        return {
            'vaild_job': res_load_job.get('vaild_job'),
            'comment_msg': res_load_job.get('data'),
            'comment_id': res_load_job.get('comment_id'),
            'link_job': res_load_job.get('link_job'),
            'buff_id': job.get('buff_id'),
            'type_job': job.get('type'),
            'type_reaction': res_load_job.get('type_reaction'),
        }

    def skip_job(self, job):
        buff_id = job.get('buff_id')
        if not buff_id:
            print(Fore.RED + 'Job không có buff_id → skip')
            return

        json_data = {'buff_id': buff_id}

        try:
            response = self.session.post(
                f'{self.base_url}/buff/report-buff',
                headers=self.default_headers,
                json=json_data,
                timeout=10,
                proxies=self.proxy
            )

            data = response.json()
            print(data)

            if data.get('status') is True or data.get('code') == 200:
                print(Fore.GREEN + 'Báo lỗi thành công.')
            else:
                print(Fore.YELLOW + 'Báo lỗi thất bại (API từ chối).')

        except Exception as e:
            print(Fore.RED + f'Báo lỗi thất bại: {e}')

    def submit_job(self, json_job, link_share=''):
        try:
            json_data = {
                'buff_id': json_job['buff_id'],
                'comment': None,
                'comment_id': None,
                'code_submit': None,
                'attachments': [],
                'link_share': '',
                'code': '',
                'is_from_mobile': True,
                'type': json_job['type_job'],
                'sub_id': None,
                'data': None,
            }

            if json_job['type_job'] == 'like_facebook':
                json_data['comment'] = 'tt nha'
            elif json_job['type_job'] == 'like_poster':
                json_data['comment'] = json_job.get('data')
                json_data['comment_id'] = json_job.get('comment_id')
            elif json_job['type_job'] == 'review_facebook':
                json_data['comment'] = 'Helo Bạn chúc Bạn sức khỏe '
                json_data['link_share'] = link_share

            response = self.session.post(
                'https://api-v2.bumx.vn/api/buff/submit-mission',
                headers=self.default_headers,
                json=json_data,
                timeout=10,
                proxies=self.proxy
            ).json()

            print(json.dumps(response, indent=4, ensure_ascii=False))
            return response

        except Exception as e:
            print(Fore.RED + f'Lỗi khi nhấn hoàn thành nv: {e}')
            return None

class FB:
	def __init__(self,cookie,proxy=None,use_main_account='n'):
		try:
			self.cookie = cookie
			self.proxy_raw = proxy 
			self.proxy = None 
			self.session = requests.Session()
			self.s = self.session
			self.user_id = cookie.split('c_user=')[1].split(';')[0]
			self.lsd = None
			self.fb_dtsg = None
			self.jazoest = None
			self.session_id = None
			self.headers = None 
			self.app_id = None
			self.token_EAAB=None
			self.token_EAAGNO=None
			self.token_EAAD6V7=None
			if use_main_account=='y':
				self.list_cookie_page=[self.cookie]
				self.list_id_page=[self.user_id]
			else:
				self.list_cookie_page=[]
				self.list_id_page=[]
			try:
				if proxy:
					if check_proxy_fast(proxy):
						self.proxy = to_requests_proxies(proxy)
						print("Proxy OK ")
					else:
						print("Proxy DIE → không dùng proxy")
						self.proxy = None
				else:
					self.proxy = None


				headers_get_profile ={'authority': 'www.facebook.com', 'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9', 'accept-language': 'vi', 'sec-ch-prefers-color-scheme': 'light', 'sec-ch-ua': '"Chromium";v="106", "Google Chrome";v="106", "Not;A=Brand";v="99"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"', 'sec-fetch-dest': 'document', 'sec-fetch-mode': 'navigate', 'sec-fetch-site': 'none', 'sec-fetch-user': '?1', 'upgrade-insecure-requests': '1', 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36', 'viewport-width': '1366', 'Cookie': self.cookie}

				params = { 'id': self.user_id }
				url = self.s.get(f'https://www.facebook.com/{self.user_id}', headers=headers_get_profile,proxies=self.proxy).url
				response = requests.get(url, headers=headers_get_profile, proxies=self.proxy).text
				
				with open('text.txt','w+',encoding='utf-8') as f:
					f.write(response)
					
				self.lsd=re.findall(r'"LSD",\[],{"token":".*?"',response)[0].split('":"')[1].split('"')[0]
				self.fb_dtsg = re.findall(r'\["DTSGInitialData",\[\],\{"token":"(.*?)"\}', response)[0]
				self.jazoest=re.findall('&jazoest=.*?"',response)[0].split('=')[1].split('"')[0]
				self.session_id=re.findall('"profile_session_id":".*?"',response)[0].split('":"')[1].split('"')[0]

				self.headers = {'accept': '*/*','accept-language': 'vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5','content-type': 'application/x-www-form-urlencoded','origin': 'https://www.facebook.com','priority': 'u=1, i','referer': 'https://www.facebook.com/','sec-ch-prefers-color-scheme': 'light','sec-ch-ua': '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"','sec-ch-ua-full-version-list': '"Chromium";v="142.0.7444.135", "Google Chrome";v="142.0.7444.135", "Not_A Brand";v="99.0.0.0"','sec-ch-ua-mobile': '?0','sec-ch-ua-model': '""','sec-ch-ua-platform': '"Windows"','sec-ch-ua-platform-version': '"10.0.0"','sec-fetch-dest': 'empty','sec-fetch-mode': 'cors','sec-fetch-site': 'same-origin','user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36','x-fb-friendly-name': 'CometUserFollowMutation','x-fb-lsd': self.lsd,'cookie': self.cookie,}    
				self.app_id=re.findall('"appId".*?,',response)[0].split(':')[1].split(',')[0]
				print(Fore.LIGHTGREEN_EX+f'Login thành công - {self.user_id}')
				
			except Exception as e:
				prints(255, 0, 0, f"Lỗi khởi tạo FB: {e}. Có thể Cookie/Proxy bị lỗi.")
		except Exception as e:
			print(Fore.RED+f'Lỗi khi khởi tạo: {e}')
	def get_all_profile(self):
		try:
			headers = {'accept': '*/*','accept-language': 'en-US,en;q=0.9,vi;q=0.8','content-type': 'application/x-www-form-urlencoded','origin': 'https://www.facebook.com','priority': 'u=1, i','referer': 'https://www.facebook.com/','sec-ch-prefers-color-scheme': 'light','sec-ch-ua': '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"','sec-ch-ua-full-version-list': '"Chromium";v="142.0.7444.163", "Google Chrome";v="142.0.7444.163", "Not_A Brand";v="99.0.0.0"','sec-ch-ua-mobile': '?0','sec-ch-ua-model': '""','sec-ch-ua-platform': '"Windows"',           'sec-ch-ua-platform-version': '"10.0.0"','sec-fetch-dest': 'empty','sec-fetch-mode': 'cors','sec-fetch-site': 'same-origin','user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36','x-asbd-id': '359341','x-fb-friendly-name': 'PagesCometLaunchpointUnifiedQueryPagesListRedesignedQuery','x-fb-lsd': self.lsd,'cookie': self.cookie}
			data = {'av': self.user_id,'fb_dtsg': self.fb_dtsg,'jazoest': self.jazoest,'lsd': self.lsd,'__spin_r': '1030229311','__spin_b': 'trunk','__spin_t': '1763734935','__crn': 'comet.fbweb.CometHomeRoute','fb_api_caller_class': 'RelayModern','fb_api_req_friendly_name': 'PagesCometLaunchpointUnifiedQueryPagesListRedesignedQuery','server_timestamps': 'true','variables': '{"scale":1}','doc_id': '24990774670547920'}

			response = self.s.post('https://www.facebook.com/api/graphql/',headers=headers, data=data).json()
			# with open('text.txt','w+',encoding='utf-8') as f:
			#     json.dump(response,f,indent=4)
			self.list_id_page=[]
			for page in response['data']['viewer']['actor']['additional_profiles_with_biz_tools']['edges']:
				print(f'{page['node']['id']} - {page['node']['name']}')
				self.list_id_page.append(page['node']['id'])
			for i in self.list_id_page:
				if not 'i_user' in self.cookie:
					self.list_cookie_page.append(self.cookie+f'i_user={i};')
				else:
					pattern = r"i_user=\d+"
					self.list_cookie_page.append(re.sub(pattern, f"i_user={i}", self.cookie))

		except Exception as e:
			prints(255,0,0,f'Lỗi khi lấy danh sách profile: {e}')

	def react(self,id_job,type_react,id_profile=None):
		try:
			prints(255,255,0,f'Đang reaction vào {id_job}')
			if id_profile==None:
				id_profile=self.user_id
			reac = {"LIKE": "1635855486666999","LOVE": "1678524932434102","CARE": "613557422527858","HAHA": "115940658764963","WOW": "478547315650144","SAD": "908563459236466","ANGRY": "444813342392137"}
			id_react=reac.get(type_react.upper())
			self.headers['referer']==f'https://www.facebook.com/{id_job}'
			data = {'av': str(id_profile),'fb_dtsg': self.fb_dtsg,'jazoest': self.jazoest,'lsd': self.lsd,'__spin_r': '1029958322','__spin_b': 'trunk','__spin_t': '1763286661','__crn': 'comet.fbweb.CometPhotoRoute','fb_api_caller_class': 'RelayModern','fb_api_req_friendly_name': 'CometUFIFeedbackReactMutation','server_timestamps': 'true','variables': '{"input":{"attribution_id_v2":"CometPhotoRoot.react,comet.mediaviewer.photo,via_cold_start,'+str(time.time()*1000)+',926224,,,","feedback_id":"'+str(encode_to_base64(f'feedback:{id_job}'))+'","feedback_reaction_id":"'+str(id_react)+'","feedback_source":"MEDIA_VIEWER","is_tracking_encrypted":true,"tracking":[],"session_id":"'+str(self.session_id)+'","downstream_share_session_id":"d1f3da6b-695a-4cd8-85ba-7ac4cc99fd9e","downstream_share_session_origin_uri":"https://www.facebook.com/'+str(id_job)+'","downstream_share_session_start_time":"'+str(time.time()*1000)+'","actor_id":"'+str(id_profile)+'","client_mutation_id":"2"},"useDefaultActor":false,"__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider":false}','doc_id': '24198888476452283',}
			res=self.s.post('https://www.facebook.com/api/graphql/',  headers=self.headers, data=data,proxies=self.proxy)
			if 'viewer_feedback_reaction_info' in res.text:
				return True
			return False
		except Exception as e:
			print(e)
			return False
	def comment(self,id_job,msg,id_profile=None):
		try:
			prints(255,255,0,f'Đang comment vào {id_job}')
			if id_profile==None:
				id_profile=self.user_id
			self.headers['referer']==f'https://www.facebook.com/{id_job}'
			data = {'av': id_profile,'fb_dtsg': self.fb_dtsg,'jazoest': self.jazoest,'lsd': self.lsd,'__crn': 'comet.fbweb.CometPhotoRoute','fb_api_caller_class': 'RelayModern','fb_api_req_friendly_name': 'useCometUFICreateCommentMutation','server_timestamps': 'true','variables': '{"feedLocation":"COMET_MEDIA_VIEWER","feedbackSource":65,"groupID":null,"input":{"client_mutation_id":"2","actor_id":"'+str(id_profile)+'","attachments":null,"feedback_id":"'+encode_to_base64(f'feedback:{id_job}')+'","formatting_style":null,"message":{"ranges":[],"text":"'+msg+'"},"attribution_id_v2":"CometPhotoRoot.react,comet.mediaviewer.photo,via_cold_start,'+str(int(time.time()*1000))+',690140,,,","vod_video_timestamp":null,"is_tracking_encrypted":true,"tracking":["{\\"assistant_caller\\":\\"comet_above_composer\\",\\"conversation_guide_session_id\\":null,\\"conversation_guide_shown\\":null}"],"feedback_source":"MEDIA_VIEWER","idempotence_token":"client:'+str(uuid.uuid4())+'","session_id":"'+self.session_id+'","downstream_share_session_id":"d1f3da6b-695a-4cd8-85ba-7ac4cc99fd9e","downstream_share_session_origin_uri":"https://www.facebook.com/'+str(id_job)+'","downstream_share_session_start_time":"'+str(int(time.time()*1000))+'"},"inviteShortLinkKey":null,"renderLocation":null,"scale":1,"useDefaultActor":false,"focusCommentID":null,"__relay_internal__pv__CometUFICommentAvatarStickerAnimatedImagerelayprovider":false,"__relay_internal__pv__IsWorkUserrelayprovider":false}','doc_id': '25082280574724522',}
			response = self.s.post('https://www.facebook.com/api/graphql/', headers=self.headers, data=data, proxies=self.proxy)
			# with open('text.json','w+',encoding='utf-8') as f:
			# 	json.dump(response.json(),f,indent=4,ensure_ascii=False)
			
			id_cmt=decode_base64(str(response.json()['data']['comment_create']['feedback_comment_edge']['node']['comment_action_links'][0]['comment']['id'])).split(':')[1]
			# print(json.dumps(response.json(),indent=4,ensure_ascii=False))
			print(Fore.GREEN+f'Đã CMT thành công | ID CMT: {id_cmt}')
			return True
		except Exception as e:
			print(e)
			return False
	def check_cookie(self):
		# return True nếu còn dùng dược, False nếu không dùng được cookie
		try:
			response = self.session.get('https://www.facebook.com/', headers=self.headers,proxies=self.proxy)
			if '601051028565049' in response.text:
				print("Tài khoản bị cảnh báo!")
				return False
			if '1501092823525282' in response.text:
				print('Checkpoint 282')
				return False
			if '828281030927956' in response.text:
				print('Checkpoint 956')
				return False
			if 'title="Log in to Facebook">' in response.text:
				print('COOKIE OUT')
				return False
			else:
				return True
		except Exception as e: 
			print(Fore.RED+f'Lỗi khi kiểm tra trạng thái tài khoản: {e}')
			return False

def LAMJOB(fb,json_job):
	try:
		id_job=get_id(json_job.get('link_job'))
		print(f'ID nhiệm vụ: {id_job}| link: {json_job['link_job']}')
		if json_job.get('type_job')=='like_facebook':
			return fb.react(id_job,json_job.get('type_reaction','LIKE'))
		elif json_job.get('type_job')=='like_poster':
			return fb.comment(id_job,json_job.get('comment_msg',''))
	except Exception as e:
		print(Fore.RED+f'Lỗi khi làm job: {e}')
		return False
class cauhinh:
	def __init__(self):
		self.file_auth='auth_bumx.json'
		self.file_cookie_fb='list_cookie_fb.json'
	def read_auth(self):
		if os.path.exists(self.file_auth):
			banner()
			x=input('Có dùng lại auth đã lưu không? (y/n): ')
			if x=='y':
				with open(self.file_auth,'r',encoding='utf-8') as f:
					json_data=json.load(f)
				return json_data
		banner()
		auth = input('Nhập authorization bumx: ')
		proxy=input('Nhập proxy cho acc bumx (enter nếu không cần): ')
		json_data={
			'authorization':auth,
			'proxy':proxy
		}
		with open(self.file_auth,'w+',encoding='utf-8') as f:
			json.dump(json_data, f, ensure_ascii=False, indent=4)
		print(Fore.GREEN+f'Đã lưu auth vào file {self.file_auth}')
		return json_data
	def read_cookie_fb(self):
		if os.path.exists(self.file_cookie_fb):
			x=input('Có dùng lại cookie fb đã lưu không? (y/n): ')
			if x=='y':
				with open(self.file_cookie_fb,'r',encoding='utf-8') as f:
					return json.load(f)
		list_cookie_proxy=[]
		while True:
			cookie=input('Nhập cookie fb (enter để dừng): ')
			if cookie == '':
				break
			else:
				proxy=input('Nhập proxy (enter nếu không dùng): ')
				list_cookie_proxy.append({'cookie':cookie,'proxy':proxy})
		with open(self.file_cookie_fb,'w+',encoding='utf-8') as f:
			json.dump(list_cookie_proxy,f,ensure_ascii=False, indent=4)
		return list_cookie_proxy
		print(Fore.GREEN+f'Đã lưu cookie vào file {self.file_cookie_fb}')


import time
import random
import json

# Hàm nghỉ ngẫu nhiên để tránh spam API
def sleep_api(min_time, max_time, message=""):
    if min_time > 0 or max_time > 0:
        t = random.uniform(min_time, max_time)
        # print(f"    Waiting API {t:.1f}s... {message}") # Bỏ comment nếu muốn xem log delay
        time.sleep(t)

def refresh_ui(stats, title="ĐANG CHẠY TOOL BUMX"):
    os.system("cls" if os.name == "nt" else "clear")
    banner()
    show_status_box(stats, title)


if __name__ == "__main__":
    # ===== BƯỚC 1: KHỞI TẠO =====
    ch = cauhinh()
    auth = ch.read_auth()
    cookie_proxy = ch.read_cookie_fb()

    bumx = BUMX(auth['authorization'], auth['proxy'])

    try:
        balance = bumx.get_wallet_balance()
    except:
        print("Token lỗi hoặc không kết nối được BUMX")
        exit()

    TONGJOB = int(input("Làm bao nhiêu job thì đổi acc: "))
    delay_job_1 = int(input("Delay min (giây): "))
    delay_job_2 = int(input("Delay max (giây): "))
    delay_api_1 = int(input("API delay min: "))
    delay_api_2 = int(input("API delay max: "))

    # ===== STATUS BAN ĐẦU =====
    stats = {
        "balance": balance,
        "task": "BUMX",
        "cookie_total": len(cookie_proxy),
        "change_acc": TONGJOB,
        "earned": 0,
        "job_done": 0,
        "cookie_live": len(cookie_proxy),
        "proxy": 1 if auth['proxy'] else 0,
        "change_proxy": 50,
        "delay": f"{delay_job_1}-{delay_job_2}s",
        "cookie_block": 0,
        "job_block": 0,
        "cycle": 1,
        "user": "BUMX USER"
    }

    refresh_ui(stats, "BẮT ĐẦU CHẠY TOOL BUMX")

    # ===== BƯỚC 2: CHẠY TỪNG ACC =====
    for data_fb in cookie_proxy:
        cookie_fb = data_fb['cookie']
        proxy_fb = data_fb['proxy']

        sonv = 0
        fb = FB(cookie_fb, proxy_fb)

        if not fb.user_id:
            stats["cookie_block"] += 1
            refresh_ui(stats, "COOKIE LỖI – BỎ QUA ACC")
            continue

        bumx.connect_account_fb(fb.user_id)
        bumx.get_job_auto("like_facebook")

        # ===== BƯỚC 3 + 4: CHẠY JOB =====
        while sonv < TONGJOB:
            if not fb.check_cookie():
                stats["cookie_live"] -= 1
                refresh_ui(stats, "COOKIE DIE – ĐỔI ACC")
                break

            all_job = bumx.show_job()
            if not all_job:
                refresh_ui(stats, "ĐANG ĐỢI JOB ...")
                time.sleep(30)
                continue

            for job in all_job:
                if sonv >= TONGJOB:
                    break

                res_load = bumx.show_single_job(job)

                if not isinstance(res_load, dict):
                    stats["job_block"] += 1
                    bumx.skip_job(job)
                    refresh_ui(stats, "JOB LỖI API – SKIP")
                    continue

                json_job = bumx.format_json_job(job, res_load)

                if not json_job.get("vaild_job"):
                    bumx.skip_job(json_job)
                    continue

                start = time.time()
                delay_fb = random.randint(delay_job_1, delay_job_2)

                if LAMJOB(fb, json_job):
                    bumx.submit_job(json_job)

                    sonv += 1
                    stats["job_done"] += 1
                    stats["earned"] += 20

                    # ===== LOAD JOB MỚI =====
                    bumx.get_job_auto("like_facebook")
                    time.sleep(random.randint(delay_api_1, delay_api_2))

                    # ===== REFRESH UI SAU MỖI JOB (GIỐNG THTOOL) =====
                    refresh_ui(
                        stats,
                        f"JOB {stats['job_done']} | ACC {sonv}/{TONGJOB}"
                    )

                    sleep_time = max(0, delay_fb - (time.time() - start))
                    time.sleep(sleep_time)

                else:
                    stats["job_block"] += 1
                    bumx.skip_job(json_job)
                    refresh_ui(stats, "JOB LỖI – ĐÃ SKIP")

    refresh_ui(stats, "HOÀN THÀNH TOOL – TỔNG KẾT")