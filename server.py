

import os
from time import sleep

from flask import Flask, request, jsonify
from data_models import *
from ocr_models import *
import Config

from flask.json.provider import DefaultJSONProvider
from flasgger import Swagger
from datetime import datetime

app = Flask(__name__)
# ========== 自定义 JSON 提供器（确保中文正常显示 + 兼容 Flasgger）==========
class CustomJSONProvider(DefaultJSONProvider):
    ensure_ascii = False  # 允许非 ASCII 字符原样输出

def default(self, obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    # 兼容 Flasgger 解析时的特殊对象
    try:
        return super().default(obj)
    except TypeError:
        # 兜底处理 Flasgger 生成文档时的特殊类型
        return str(obj)

# 延迟初始化 JSON 提供器（在 Swagger 初始化后）
# 配置Swagger，显式设置headers为空字典避免迭代None
swagger_config = {
    "headers": {},  # 解决headers为None的迭代问题
    "specs": [
        {
            "endpoint": 'apispec_1',
            "route": '/apispec_1.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",  # Swagger静态资源路径
    "swagger_ui": True,  # 启用Swagger UI
    "specs_route": "/swagger/",  # Swagger UI访问路径（核心：确保路径无冲突）
    "ui_params": {
        "operationsSorter": "method",
        "tagsSorter": "alpha"
    }
}
swagger = Swagger(app, config=swagger_config)
app.json = CustomJSONProvider(app)  # 再覆盖 JSON 提供器
# 将配置导入 Flask 的 app.config
app.config['DEBUG'] = Config.DEBUG
app.config['json_as_ascii'] = False

# ========== 自定义 JSON 提供器（确保中文正常显示）==========
class CustomJSONProvider(DefaultJSONProvider):
    ensure_ascii = False  # 允许非 ASCII 字符原样输出

    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

app.json = CustomJSONProvider(app)

# ========== 初始化数据库 ==========
init_db()
user_role_flag=check_user_role()
#user_role_flag=True
if not user_role_flag :
    print('您没有使用权限，请联系管理员，电话：13874854711，微信同号！')
    sleep(1000)
    exit(0)
print('机器码验证成功，正常启动')




@app.route('/save_paper_base_data', methods=['POST'])
def save_paper_base_data():
    """
    保存报纸基础数据接口
    ---
    tags:
      - 报纸基础数据管理
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - title
            - identifier
          properties:
            title:
              type: string
              description: 报纸标题
              example: 基于Python的Flask框架实践
            identifier:
              type: string
              description: 报纸唯一标识符
              example: PY-FLASK-20240101
    responses:
      200:
        description: 保存成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 报纸基础数据保存成功
            data:
              type: object
              properties:
                id:
                  type: integer
                  example: 1
      400:
        description: 请求参数错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 参数不完整，title、identifier 均为必填项
            data:
              type: null
              example: null
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 保存失败
            data:
              type: null
              example: null
    """
    try:
        data = request.get_json()

        # 参数校验
        if not data:
            return jsonify({'code': -1, 'message': '请求参数不能为空', 'data': None}), 400

        title = data.get('title')
        identifier = data.get('identifier')

        if not title or not identifier:
            return jsonify({
                'code': -1,
                'message': '参数不完整，title、identifier 均为必填项',
                'data': None
            }), 400

        # 保存数据
        user_id = save_paper_info(title, identifier)

        return jsonify({
            'code': 0,
            'message': '报纸基础数据保存成功',
            'data': {'id': user_id}
        }), 200

    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '保存失败: ' + str(e),
            'data': None
        }), 500


@app.route('/get_paper_base_info', methods=['GET'])
def get_paper_base_info():
    """
    根据 ID 查询报纸基础数据接口
    ---
    tags:
      - 报纸基础数据管理
    parameters:
      - name: id
        in: query
        type: integer
        required: true
        description: 报纸基础信息ID
        example: 1
    responses:
      200:
        description: 查询成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 查询成功
            data:
              type: object
              properties:
                id:
                  type: integer
                  example: 1
                title:
                  type: string
                  example: 基于Python的Flask框架实践
                identifier:
                  type: string
                  example: PY-FLASK-20240101
      400:
        description: 请求参数错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: id 必须是整数
            data:
              type: null
              example: null
      404:
        description: 数据不存在
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 未找到 ID 为 1 的数据
            data:
              type: null
              example: null
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 查询失败数据库连接异常
            data:
              type: null
              example: null
    """
    try:
        id = request.args.get('id')

        if not id:
            return jsonify({
                'code': -1,
                'message': '参数 id 不能为空',
                'data': None
            }), 400

        try:
            id = int(id)
        except (ValueError, TypeError):
            return jsonify({
                'code': -1,
                'message': 'id 必须是整数',
                'data': None
            }), 400

        # 查询数据
        paper = get_paper_by_id(id)

        if not paper:
            return jsonify({
                'code': -1,
                'message': '未找到 ID 为 ' + str(id) + ' 的数据',
                'data': None
            }), 404

        return jsonify({
            'code': 0,
            'message': '查询成功',
            'data': paper
        }), 200

    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '查询失败: ' + str(e),
            'data': None
        }), 500


@app.route('/')
def index():
    """
    首页接口
    ---
    tags:
      - 基础接口
    responses:
      200:
        description: 接口列表展示
        schema:
          type: object
          properties:
            message:
              type: string
              example: 报纸数据管理系统 API
            apis:
              type: array
              items:
                type: string
                example: /save_paper_base_data (POST) - 保存报纸基础数据
    """
    return jsonify({
        'message': '报纸数据管理系统 API',
        'apis': [
            '/save_paper_base_data (POST) - 保存报纸基础数据',
            '/get_paper_base_info (GET) - 根据ID查询报纸基础数据',
            '/get_paper_base_list (GET) - 获取所有报纸基础数据',
            '/save_paper_section_data (POST) - 导入报纸版次数据',
            '/update_paper_section_data (POST) - 修改报纸版次数据',
            '/get_paper_section_info (GET) - 根据ID查询版次详情',
            '/get_paper_section_list (GET) - 根据base_id查询版次列表',
            '/save_paper_textgroup_info (POST) - 保存报纸文本信息'
        ]
    })

@app.route('/get_machine_code', methods=['GET'])
def get_machine_code():
    text = get_composite_machine_code()
    return jsonify({
        'code': 0,
        'message': '机器码',
        'data': text
    }), 200

@app.route('/test_ocr', methods=['GET'])
def test_ocr():
    """
    OCR测试接口
    ---
    tags:
      - 测试接口
    responses:
      200:
        description: 执行成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 查询成功
            data:
              type: string
              example: 执行成功
    """
    text = ocr_havon_text(r'D:\test\book_imgs\B00006_00.jpg')
    # save_paper_info('岳阳日报', '202600001')

    text=get_composite_machine_code()
    print(f"复合机器码: {text}")
    text = '执行成功'

    return jsonify({
        'code': 0,
        'message': '查询成功',
        'data': text
    }), 200


@app.route('/get_paper_base_list', methods=['GET'])
def get_paper_base_list():
    """
    获取所有报纸基础数据列表接口
    ---
    tags:
      - 报纸基础数据管理
    responses:
      200:
        description: 查询成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 查询成功
            data:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                    example: 1
                  title:
                    type: string
                    example: 基于Python的Flask框架实践
                  identifier:
                    type: string
                    example: PY-FLASK-20240101
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 查询失败数据库连接异常
            data:
              type: null
              example: null
    """
    try:
        paper_list = get_all_paper_base_info()
        return jsonify({
            'code': 0,
            'message': '查询成功',
            'data': paper_list
        }), 200
    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '查询失败: ' + str(e),
            'data': None
        }), 500


@app.route('/save_paper_section_data', methods=['POST'])
def save_paper_section_data():
    """
    导入报纸版次数据接口（支持多图片路径批量插入）
    ---
    tags:
      - 报纸版次数据管理
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - base_id
            - img_paths
          properties:
            base_id:
              type: integer
              description: 关联的paper_base_info ID
              example: 1
            img_paths:
              type: string
              description: 图片本地路径，多个路径用分号分隔
              example: D:/img1.jpg;D:/mg2.jpg
            title:
              type: string
              description: 标题
              example: 岳阳日报2024年1月版
            issued:
              type: string
              description: 出版日期
              example: 2024-01-01
            issue:
              type: string
              description: 卷期
              example: 第1卷第1期
            section_number:
              type: string
              description: 版次
              example: 第1版
            section_name:
              type: string
              description: 版名
              example: 要闻版
            pdf_link:
              type: string
              description: 整版PDF链接
              example: http://example.com/pdf/20240101.pdf
            notes:
              type: string
              description: 备注
              example: 无
            ocr_status:
              type: integer
              description: OCR处理状态（0未处理，1已处理）
              example: 0
    responses:
      200:
        description: 导入成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 成功导入2条版次数据
            data:
              type: object
              properties:
                inserted_ids:
                  type: array
                  items:
                    type: integer
                    example: 1
      400:
        description: 请求参数错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 参数不完整，base_id和img_paths为必填项
            data:
              type: null
              example: null
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 导入失败数据库连接异常
            data:
              type: null
              example: null
    """
    try:
        data = request.get_json()

        # 基础参数校验
        if not data:
            return jsonify({'code': -1, 'message': '请求参数不能为空', 'data': None}), 400

        base_id = data.get('base_id')
        img_paths = data.get('img_paths')

        if not base_id or not img_paths:
            return jsonify({
                'code': -1,
                'message': '参数不完整，base_id和img_paths为必填项',
                'data': None
            }), 400

        # 校验base_id是否为整数
        try:
            base_id = int(base_id)
        except (ValueError, TypeError):
            return jsonify({
                'code': -1,
                'message': 'base_id必须是整数',
                'data': None
            }), 400

        # 校验base_id是否存在于paper_base_info表
        if not get_paper_by_id(base_id):
            return jsonify({
                'code': -1,
                'message': f'base_id={base_id}不存在于报纸基础信息表',
                'data': None
            }), 400

        # 提取可选参数
        title = data.get('title')
        issued = data.get('issued')
        issue = data.get('issue')
        section_number = data.get('section_number')
        section_name = data.get('section_name')
        pdf_link = data.get('pdf_link')
        notes = data.get('notes')
        ocr_status = data.get('ocr_status', 0)  # 新增，默认0

        inserted_ids = batch_save_paper_section_info(
            base_id=base_id,
            title=title,
            issued=issued,
            issue=issue,
            section_number=section_number,
            section_name=section_name,
            pdf_link=pdf_link,
            notes=notes,
            img_paths=img_paths,
            ocr_status=ocr_status
        )

        return jsonify({
            'code': 0,
            'message': f'成功导入{len(inserted_ids)}条版次数据',
            'data': {'inserted_ids': inserted_ids}
        }), 200

    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '导入失败: ' + str(e),
            'data': None
        }), 500


@app.route('/update_paper_section_data', methods=['POST'])
def update_paper_section_data():
    """
    修改报纸版次数据接口（禁止修改base_id）
    ---
    tags:
      - 报纸版次数据管理
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - id
          properties:
            id:
              type: integer
              description: 版次信息ID
              example: 1
            title:
              type: string
              description: 标题
              example: 岳阳日报2024年1月版（更新）
            issued:
              type: string
              description: 出版日期
              example: 2024-01-02
            issue:
              type: string
              description: 卷期
              example: 第1卷第2期
            section_number:
              type: string
              description: 版次
              example: 第2版
            section_name:
              type: string
              description: 版名
              example: 财经版
            pdf_link:
              type: string
              description: 整版PDF链接
              example: http://example.com/pdf/20240102.pdf
            notes:
              type: string
              description: 备注
              example: 已更新
    responses:
      200:
        description: 修改成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 版次数据修改成功
            data:
              type: null
              example: null
      400:
        description: 请求参数错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 未修改任何数据（无更新字段或记录不存在）
            data:
              type: null
              example: null
      404:
        description: 数据不存在
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 未找到ID为1的版次数据
            data:
              type: null
              example: null
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 修改失败数据库连接异常
            data:
              type: null
              example: null
    """
    try:
        data = request.get_json()

        # 基础参数校验
        if not data:
            return jsonify({'code': -1, 'message': '请求参数不能为空', 'data': None}), 400

        section_id = data.get('id')
        if not section_id:
            return jsonify({
                'code': -1,
                'message': '参数id不能为空',
                'data': None
            }), 400

        # 校验id是否为整数
        try:
            section_id = int(section_id)
        except (ValueError, TypeError):
            return jsonify({
                'code': -1,
                'message': 'id必须是整数',
                'data': None
            }), 400

        # 校验记录是否存在
        if not get_paper_section_by_id(section_id):
            return jsonify({
                'code': -1,
                'message': f'未找到ID为{section_id}的版次数据',
                'data': None
            }), 404

        # 提取可选更新参数
        title = data.get('title')
        issued = data.get('issued')
        issue = data.get('issue')
        section_number = data.get('section_number')
        section_name = data.get('section_name')
        pdf_link = data.get('pdf_link')
        notes = data.get('notes')

        # 执行更新
        update_result = update_paper_section_info(
            section_id=section_id,
            title=title,
            issued=issued,
            issue=issue,
            section_number=section_number,
            section_name=section_name,
            pdf_link=pdf_link,
            notes=notes
        )

        if update_result:
            return jsonify({
                'code': 0,
                'message': '版次数据修改成功',
                'data': None
            }), 200
        else:
            return jsonify({
                'code': -1,
                'message': '未修改任何数据（无更新字段或记录不存在）',
                'data': None
            }), 400

    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '修改失败: ' + str(e),
            'data': None
        }), 500


@app.route('/get_paper_section_info', methods=['GET'])
def get_paper_section_info():
    """
    根据ID查询报纸版次详情接口
    ---
    tags:
      - 报纸版次数据管理
    parameters:
      - name: id
        in: query
        type: integer
        required: true
        description: 版次信息ID
        example: 1
    responses:
      200:
        description: 查询成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 查询成功
            data:
              type: object
              properties:
                id:
                  type: integer
                  example: 1
                base_id:
                  type: integer
                  example: 1
                title:
                  type: string
                  example: 岳阳日报2024年1月版
                issued:
                  type: string
                  example: 2024-01-01
                issue:
                  type: string
                  example: 第1卷第1期
                section_number:
                  type: string
                  example: 第1版
                section_name:
                  type: string
                  example: 要闻版
                pdf_link:
                  type: string
                  example: http://example.com/pdf/20240101.pdf
                notes:
                  type: string
                  example: 无
                img_paths:
                  type: string
                  example: D:/img1.jpg;D:/img2.jpg
                ocr_status:
                  type: integer
                  example: 0
      400:
        description: 请求参数错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: id 必须是整数
            data:
              type: null
              example: null
      404:
        description: 数据不存在
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 未找到ID为1的版次数据
            data:
              type: null
              example: null
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 查询失败数据库连接异常
            data:
              type: null
              example: null
    """
    try:
        section_id = request.args.get('id')

        if not section_id:
            return jsonify({
                'code': -1,
                'message': '参数id不能为空',
                'data': None
            }), 400

        # 校验id是否为整数
        try:
            section_id = int(section_id)
        except (ValueError, TypeError):
            return jsonify({
                'code': -1,
                'message': 'id必须是整数',
                'data': None
            }), 400

        # 查询数据
        section_info = get_paper_section_by_id(section_id)
        if not section_info:
            return jsonify({
                'code': -1,
                'message': f'未找到ID为{section_id}的版次数据',
                'data': None
            }), 404

        return jsonify({
            'code': 0,
            'message': '查询成功',
            'data': section_info
        }), 200

    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '查询失败: ' + str(e),
            'data': None
        }), 500


@app.route('/get_paper_section_list', methods=['GET'])
def get_paper_section_list():
    """
    根据base_id查询报纸版次列表接口
    ---
    tags:
      - 报纸版次数据管理
    parameters:
      - name: base_id
        in: query
        type: integer
        required: true
        description: 关联的paper_base_info ID
        example: 1
    responses:
      200:
        description: 查询成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 查询到2条版次数据
            data:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                    example: 1
                  base_id:
                    type: integer
                    example: 1
                  title:
                    type: string
                    example: 岳阳日报2024年1月版
                  issued:
                    type: string
                    example: 2024-01-01
                  issue:
                    type: string
                    example: 第1卷第1期
                  section_number:
                    type: string
                    example: 第1版
                  section_name:
                    type: string
                    example: 要闻版
                  pdf_link:
                    type: string
                    example: http://example.com/pdf/20240101.pdf
                  notes:
                    type: string
                    example: 无
                  img_paths:
                    type: string
                    example: D:/img1.jpg;D:/img2.jpg
                  ocr_status:
                    type: integer
                    example: 0
      400:
        description: 请求参数错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: base_id必须是整数
            data:
              type: null
              example: null
      404:
        description: 基础数据不存在
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: base_id=1不存在于报纸基础信息表
            data:
              type: null
              example: null
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 查询失败数据库连接异常
            data:
              type: null
              example: null
    """
    try:
        base_id = request.args.get('base_id')

        if not base_id:
            return jsonify({
                'code': -1,
                'message': '参数base_id不能为空',
                'data': None
            }), 400

        # 校验base_id是否为整数
        try:
            base_id = int(base_id)
        except (ValueError, TypeError):
            return jsonify({
                'code': -1,
                'message': 'base_id必须是整数',
                'data': None
            }), 400

        # 校验base_id是否存在
        if not get_paper_by_id(base_id):
            return jsonify({
                'code': -1,
                'message': f'base_id={base_id}不存在于报纸基础信息表',
                'data': None
            }), 404

        # 查询列表
        section_list = get_paper_section_list_by_base_id(base_id)

        return jsonify({
            'code': 0,
            'message': f'查询到{len(section_list)}条版次数据',
            'data': section_list
        }), 200

    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '查询失败: ' + str(e),
            'data': None
        }), 500


@app.route('/delete_paper_section_info', methods=['DELETE'])
def delete_paper_section_by_id():
    """
    根据 ID 删除报纸版次数据接口
    ---
    tags:
      - 报纸版次数据管理
    parameters:
      - name: id
        in: query
        type: integer
        required: true
        description: 要删除的版次数据ID
        example: 1
    responses:
      200:
        description: 删除成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: ID 为 1 的数据删除成功
            data:
              type: null
              example: null
      400:
        description: 请求参数错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: id 必须是整数
            data:
              type: null
              example: null
      404:
        description: 数据不存在
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 未找到 ID 为 1 的数据或删除失败
            data:
              type: null
              example: null
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 删除失败数据库连接异常
            data:
              type: null
              example: null
    """
    try:
        # 获取删除的 ID 参数
        id = request.args.get('id')

        if not id:
            return jsonify({
                'code': -1,
                'message': '参数 id 不能为空',
                'data': None
            }), 400

        try:
            id = int(id)
        except (ValueError, TypeError):
            return jsonify({
                'code': -1,
                'message': 'id 必须是整数',
                'data': None
            }), 400

        # 执行删除操作
        delete_success = delete_paper_sectioninfo_by_id(id)

        if not delete_success:
            return jsonify({
                'code': -1,
                'message': f'未找到 ID 为 {id} 的数据或删除失败',
                'data': None
            }), 404

        return jsonify({
            'code': 0,
            'message': f'ID 为 {id} 的数据删除成功',
            'data': None
        }), 200

    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '删除失败: ' + str(e),
            'data': None
        }), 500


@app.route('/save_paper_textgroup_info', methods=['POST'])
def save_paper_textgroup_info():
    """
    保存报纸文本信息接口
    ---
    tags:
      - 报纸文本信息管理
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - sectionId
            - content
          properties:
            sectionId:
              type: integer
              description: 版次ID，对应paper_section_info表的id
              example: 1
            content:
              type: string
              description: 正文内容
              example: 这是正文内容
    responses:
      200:
        description: 保存成功
        schema:
          type: object
          properties:
            code:
              type: integer
              example: 0
            message:
              type: string
              example: 文本信息保存成功
            data:
              type: object
              properties:
                id:
                  type: integer
                  example: 1
      400:
        description: 请求参数错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 参数不完整，sectionId和body为必填项
            data:
              type: null
              example: null
      404:
        description: 版次数据不存在
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: sectionId=1不存在于版次信息表
            data:
              type: null
              example: null
      500:
        description: 服务器内部错误
        schema:
          type: object
          properties:
            code:
              type: integer
              example: -1
            message:
              type: string
              example: 保存失败数据库连接异常
            data:
              type: null
              example: null
    """
    try:
        data = request.get_json()

        # 基础参数校验
        if not data:
            return jsonify({'code': -1, 'message': '请求参数不能为空', 'data': None}), 400

        section_id = data.get('sectionId')
        content = data.get('content')

        if not section_id or not content:
            return jsonify({
                'code': -1,
                'message': '参数不完整，sectionId和content为必填项',
                'data': None
            }), 400

        # 校验sectionId是否为整数
        try:
            section_id = int(section_id)
        except (ValueError, TypeError):
            return jsonify({
                'code': -1,
                'message': 'sectionId必须是整数',
                'data': None
            }), 400

        # 校验section_id是否存在于paper_section_info表
        if not get_paper_section_by_id(section_id):
            return jsonify({
                'code': -1,
                'message': f'sectionId={section_id}不存在于版次信息表',
                'data': None
            }), 404
        
        
        # 提取可选参数
        text_number = data.get('textNumber')
        column = data.get('column')
        overline = data.get('overline')
        headline = data.get('headline')
        subheadline = data.get('subheadline')
        subheading = data.get('subheading')
        head_all_position = data.get('headAllPosition')
        text_position = data.get('textPosition')
        contributor = data.get('contributor')
        other_position = data.get('otherPosition')
        column_position = data.get('columnPosition')
        overline_position = data.get('overlinePosition')
        headline_position = data.get('headlinePosition')
        subheadline_position = data.get('subheadlinePosition')
        subheading_position = data.get('subheadingPosition')
        body_position = data.get('bodyPosition')
        contributorPosition = data.get('contributorPosition')
        ocr_status = data.get('ocrStatus', 0)

        new_id = save_paper_textgroup_info(
            section_id=section_id,
            body=content,
            text_number=text_number,
            column=column,
            overline=overline,
            headline=headline,
            subheadline=subheadline,
            subheading=subheading,
            head_all_position=head_all_position,
            text_position=text_position,
            contributor=contributor,
            other_position=other_position,
            column_position=column_position,
            overline_position=overline_position,
            headline_position=headline_position,
            subheadline_position=subheadline_position,
            subheading_position=subheading_position,
            body_position=body_position,
            contributorPosition=contributorPosition,
            ocr_status=ocr_status
        )
        

        return jsonify({
            'code': 0,
            'message': '文本信息保存成功',
            'data': {'id': new_id}
        }), 200

    except Exception as e:
        return jsonify({
            'code': -1,
            'message': '保存失败: ' + str(e),
            'data': None
        }), 500


if __name__ == '__main__':
    host = Config.HOST
    port = Config.PORT
    debug = Config.DEBUG
    app.run(host=host, port=port, debug=debug, use_reloader=False)