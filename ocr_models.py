import os
import requests
import base64
import Config
import  json
import subprocess
import hashlib

def get_composite_machine_code():
    def run_wmic_command(command):
        try:
            # 优化：指定编码为gbk（适配Windows默认输出编码），避免中文/特殊字符乱码
            output = subprocess.check_output(
                command, 
                shell=True, 
                text=True, 
                encoding='gbk',
                stderr=subprocess.DEVNULL  # 屏蔽错误输出，避免干扰结果
            )
            # 优化：去除多余空格、空行，处理输出格式
            lines = [line.strip() for line in output.splitlines() if line.strip()]
            # 确保获取到有效数据（跳过表头，取第一行有效内容）
            if len(lines) >= 2:
                return lines[1].strip()
            # 特殊处理：部分设备序列号可能在第一行（无表头）
            elif len(lines) == 1:
                return lines[0].strip()
            return ""
        except subprocess.CalledProcessError:
            return ""
        except Exception as e:
            # 新增：捕获其他异常（如权限、命令不存在）
            print(f"执行命令异常：{str(e)}")
            return ""

    # 修正：优化wmic命令，增加参数确保获取有效序列号
    # 主板序列号：指定get serialnumber，部分设备需用product get identifyingnumber
    board_serial = run_wmic_command("wmic baseboard get serialnumber") or run_wmic_command("wmic baseboard product get identifyingnumber")
    # CPU ID：优化命令，确保获取processorid（部分CPU需用deviceid）
    cpu_id = run_wmic_command("wmic cpu get processorid") or run_wmic_command("wmic cpu get deviceid")
    # 硬盘序列号：指定索引0（默认取第一个硬盘），避免多硬盘返回空
    disk_serial = run_wmic_command("wmic diskdrive where index=0 get serialnumber")

    # 新增：空值兜底处理，避免组合字符串为空
    board_serial = board_serial if board_serial else "NO_BOARD"
    cpu_id = cpu_id if cpu_id else "NO_CPU"
    disk_serial = disk_serial if disk_serial else "NO_DISK"

    # 组合字符串（修正原print语句参数错误，补充完整变量）
    combined_string = f"{board_serial}-{cpu_id}-{disk_serial}"
    print(f'您的机器码字符串：主板序列号={board_serial}，CPU ID={cpu_id}，硬盘序列号={disk_serial}，组合字符串={combined_string}')
    
    # 生成MD5哈希值（保持原逻辑，转为大写）
    md5_hash = hashlib.md5(combined_string.encode()).hexdigest()
    return md5_hash.upper()



download_url = 'http://220.168.54.220:5555/Data/ocr/json/'
json_entry_path =Config.json_entry_path

def image_to_base64(image_path):
    # 以二进制模式读取图片
    with open(image_path, 'rb') as image_file:
        # 读取图片的二进制数据
        binary_data = image_file.read()
        # 将二进制数据转换为Base64编码
        base64_encoded_data = base64.b64encode(binary_data)
        # 将Base64编码的数据转换为字符串
        base64_string = base64_encoded_data.decode('utf-8')
        # print(base64_string)
        return base64_string


data = {
    'token': Config.OCR_TOKEN,
    'email': Config.OCR_USERNAME,
    'det_mode': 'auto',
    'return_position': 'true'
}
headers = {
    'Content-Type': 'application/x-www-form-urlencoded'
}

def download_file(file_url, filename):
    print(file_url, filename)
    # 发送GET请求
    response = requests.get(file_url, stream=True)
    # print(response.text)
    # 检查请求是否成功
    if response.status_code == 200:
        # 写入文件
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    f.write(chunk)
        # print("file downloaded successfully.",filename)
    else:
        print("Failed to download audio file.", filename)

def ocr_havon_text(img):
    print(img)
    lines = []
    try:
        files = {'file': open(img, 'rb')}
        data1 = {
            'token': '1234567890'
        }
        response = requests.post(Config.HANVON_HOST + '/ocr', files=files, data=data1, timeout=60)
        print('11111:', response.text)
        resp = json.loads(response.text)
        filename = resp['data']['fileName']
        filename = filename.replace('/', '')
        json_url = download_url + filename + '.json'
        json_entry_file = os.path.join(json_entry_path, filename + '.json')
        download_file(json_url, json_entry_file)
        data1 = {
            'token': '1234567890',
            'fileName': filename
        }
        response = requests.post(Config.HANVON_HOST + '/deleteTempFile', data=data1)
    except:
        print('数据处理出异常')
    return "\n".join(lines)

def ocr_yudi_text(img):
    print(img)
    data['image'] = image_to_base64(img)

    lines = []
    try:
        response = requests.post(Config.OCR_HOST + '/ocr_api', data=data, headers=headers)
        # print(response.text)
        # 检查请求是否成功
        if response.status_code == 200:
            for line in response.json()['data']['texts']:
                lines.append(line + '\n')
    except:
        print('数据处理出异常')
    return "\n".join(lines)

def check_user_role():
    machine_code = get_composite_machine_code()
    print('您的机器码为：',machine_code)
    data['machine_code'] = machine_code
    headers1 = {
        'Content-Type': 'application/json;charset=utf-8'
    }

    try:
        response = requests.post(Config.OCR_HOST + '/check_machine_code', json=data, headers=headers1)
        print(response.text)
        if response.status_code == 200:
            if response.json()['message'] == 'success':
                return True
            else:
                return False
        else:
            return False
    except:
        return False