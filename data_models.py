import sqlite3
import os

# 数据库文件路径
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paper.db')


def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 使查询结果可以通过列名访问
    return conn


def init_db():
    """初始化数据库，创建 paper_base_info 和 paper_section_info 表"""
    conn = get_connection()
    cursor = conn.cursor()

    # 创建报纸基础信息表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paper_base_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            identifier TEXT NOT NULL
        )
    """)

    # 创建报纸版次信息表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paper_section_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            base_id INTEGER NOT NULL,
            title TEXT,
            issued TEXT,
            issue TEXT,
            section_number TEXT,
            section_name TEXT,
            pdf_link TEXT,
            notes TEXT,
            img_path TEXT,
            ocr_status INTEGER DEFAULT 0,  -- 0未ocr，1ocr中，2已ocr
            FOREIGN KEY (base_id) REFERENCES paper_base_info (id)
        )
    """)

    # 创建报纸文本信息表
    cursor.execute("""
           CREATE TABLE IF NOT EXISTS paper_textgroup_info (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               section_id INTEGER NOT NULL, -- 版次ID，对应paper_section_info表的id
               text_number TEXT,    -- 文本编目号
               column TEXT,  -- 栏目
               overline TEXT,  -- 引题
               headline TEXT,  -- 标题
               subheadline TEXT,  -- 副题
               subheading TEXT,  -- 小标题
               body TEXT,  -- 正文
               head_all_position TEXT,  -- 标题整体坐标
               text_position TEXT,  -- 篇目坐标。本篇内容整体坐标
               contributor TEXT,  -- 责任者名称
               other_position TEXT,  -- 内截坐标。非必备节点，被完全嵌入到本篇的其他篇的区域
               column_position TEXT,  -- 栏目坐标。字坐标
               overline_position TEXT,  -- 引题坐标。字坐标
               headline_position TEXT,  -- 标题坐标
               subheadline_position TEXT,  -- 副题坐标
               subheading_position TEXT,  -- 小标题坐标
               body_position TEXT,  -- 正文坐标
               contributorPosition TEXT,  -- 责任者名称坐标
               ocr_status INTEGER DEFAULT 0,  -- 0未ocr，1ocr中，2已ocr
               FOREIGN KEY (section_id) REFERENCES paper_section_info (id)
           )
       """)

    # 创建section_id字段索引
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_paper_textgroup_section_id 
        ON paper_textgroup_info (section_id);
    """)

    # 创建报纸文本内容信息表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paper_text_content_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,          -- 主键ID，自动递增
            textgroup_id INTEGER NOT NULL,                 -- 版次ID，对应paper_textgroup_info表的id
            text_number TEXT,                              -- 文本序号
            text_position TEXT,                            -- 文本坐标
            text_content TEXT,                             -- 文本内容
            json_path TEXT,                                -- 正文json文件路径
            ocr_status INTEGER DEFAULT 0,                  -- 0未ocr，1ocr中，2已ocr
            FOREIGN KEY (textgroup_id) REFERENCES paper_textgroup_info (id)
        )
    """)

    # 创建textgroup_id索引
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_paper_text_content_textgroup_id 
        ON paper_text_content_info (textgroup_id);
    """)

    # 创建报纸附图信息表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paper_attachment_image_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,         -- 主键ID，自动递增
            textgroup_id INTEGER NOT NULL,                -- 版次ID，对应paper_textgroup_info表的id
            image_number TEXT,                            -- 附图号
            image_position TEXT,                          -- 附图坐标
            FOREIGN KEY (textgroup_id) REFERENCES paper_textgroup_info (id)
        )
    """)

    #创建textgroup_id索引
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_paper_attachment_image_textgroup_id 
        ON paper_attachment_image_info (textgroup_id);
    """)


    # 创建报纸文本信息表（原有内容保持不变）
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paper_textgroup_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            section_id INTEGER NOT NULL, -- 版次ID，对应paper_section_info表的id
            text_number TEXT,    -- 文本编目号
            column TEXT,  -- 栏目
            overline TEXT,  -- 引题
            headline TEXT,  -- 标题
            subheadline TEXT,  -- 副题
            subheading TEXT,  -- 小标题
            body TEXT,  -- 正文
            head_all_position TEXT,  -- 标题整体坐标
            text_position TEXT,  -- 篇目坐标。本篇内容整体坐标
            contributor TEXT,  -- 责任者名称
            other_position TEXT,  -- 内截坐标。非必备节点，被完全嵌入到本篇的其他篇的区域
            column_position TEXT,  -- 栏目坐标。字坐标
            overline_position TEXT,  -- 引题坐标。字坐标
            headline_position TEXT,  -- 标题坐标
            subheadline_position TEXT,  -- 副题坐标
            subheading_position TEXT,  -- 小标题坐标
            body_position TEXT,  -- 正文坐标
            contributorPosition TEXT,  -- 责任者名称坐标
            ocr_status INTEGER DEFAULT 0,  -- 0未ocr，1ocr中，2已ocr
            FOREIGN KEY (base_id) REFERENCES paper_base_info (id)
        )
    """)

    # 创建section_id字段索引（原有索引）
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_paper_textgroup_section_id 
        ON paper_textgroup_info (section_id);
    """)

    # 新增：创建报纸转版信息表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paper_jumpbody_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            textgroup_id INTEGER NOT NULL,   -- 版次ID，对应paper_textgroup_info表的id
            jump_page TEXT,                  -- 转版版次
            other_position TEXT,             -- 内截坐标。非必备节点，被完全嵌入到本篇的其他篇的区域
            jump_body TEXT,                  -- 转版正文
            jump_position TEXT,              -- 转版坐标
            ocr_status INTEGER DEFAULT 0,    -- 0未ocr，1ocr中，2已经ocr，默认为0
            json_path TEXT,                  -- JSON 文件路径
            FOREIGN KEY (textgroup_id) REFERENCES paper_textgroup_info (id)
        )
    """)

    # 创建textgroup_id索引
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_paper_jumpbody_textgroup_id 
        ON paper_jumpbody_info (textgroup_id);
    """)

    # 新增：创建报纸图片信息表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paper_picture_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            textgroup_id INTEGER NOT NULL,   -- 版次ID，对应paper_textgroup_info表的id
            column TEXT,                     -- 栏目
            image_overline TEXT,             -- 图片引题
            image_headline TEXT,             -- 图片标题
            image_subheadline TEXT,          -- 图片副题
            head_position TEXT,              -- 标题坐标
            text_position TEXT,              -- 篇目坐标
            image_contributor TEXT,          -- 图片责任者
            column_postion TEXT,             -- 栏目坐标
            image_overline_postion TEXT,     -- 图片引题坐标
            image_headline_postion TEXT,     -- 图片标题坐标
            image_subheadline_postion TEXT,  -- 图片副题坐标
            image_contributor_postion TEXT,  -- 图片责任者坐标
            ocr_status INTEGER DEFAULT 0,    -- 0未ocr，1ocr中，2已经ocr，默认为0
            FOREIGN KEY (textgroup_id) REFERENCES paper_textgroup_info (id)
        )
    """)

    # 创建textgroup_id 索引
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_paper_picture_textgroup_id 
        ON paper_picture_info (textgroup_id);
    """)

    conn.commit()
    conn.close()
    print("数据库初始化完成，paper_base_info 和 paper_section_info 表已创建")


def save_paper_info(title, identifier):
    """
    保存报纸基础信息到 paper_base_info 表

    参数:
        title: 标题
        identifier: 标识符

    返回:
        插入数据的 id
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        'INSERT INTO paper_base_info (title, identifier) VALUES (?, ?)',
        (title, identifier)
    )

    user_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return user_id


def get_paper_by_id(id):
    """
    根据 ID 查询报纸基础数据

    参数:
        id: 报纸基础信息 ID

    返回:
        报纸基础数据字典，如果未找到返回 None
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        'SELECT id, title, identifier FROM paper_base_info WHERE id = ?',
        (id,)
    )

    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            'id': row['id'],
            'title': row['title'],
            'identifier': row['identifier']
        }
    return None


def get_all_paper_base_info():
    """
    获取 paper_base_info 表全部数据

    返回:
        列表，每个元素为字典 {id, title, identifier}
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT id, title, identifier FROM paper_base_info')
    rows = cursor.fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            'id': row['id'],
            'title': row['title'],
            'identifier': row['identifier']
        })
    return result


# 2. 批量插入函数增加 ocr_status 默认传参
def batch_save_paper_section_info(base_id, img_paths, title=None, issued=None,
                                  issue=None, section_number=None, section_name=None,
                                  pdf_link=None, notes=None, ocr_status=0):
    """
    批量保存报纸版次信息（根据分号分隔的img_paths插入多条记录）
    """
    # 分割图片路径，去除空值
    img_path_list = [path.strip() for path in img_paths.split(';') if path.strip()]
    if not img_path_list:
        return []

    conn = get_connection()
    cursor = conn.cursor()
    inserted_ids = []

    for img_path in img_path_list:
        cursor.execute("""
            INSERT INTO paper_section_info (
                base_id, title, issued, issue, section_number, 
                section_name, pdf_link, notes, img_path, ocr_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (base_id, title, issued, issue, section_number,
              section_name, pdf_link, notes, img_path, ocr_status))
        inserted_ids.append(cursor.lastrowid)

    conn.commit()
    conn.close()
    return inserted_ids


# 3. 修改函数增加 ocr_status
def update_paper_section_info(section_id, title=None, issued=None, issue=None,
                              section_number=None, section_name=None, pdf_link=None,
                              notes=None, img_path=None, ocr_status=None):
    """
    修改报纸版次信息（禁止修改base_id）
    """
    # 构建更新字段和参数
    update_fields = []
    params = []

    if title is not None:
        update_fields.append("title = ?")
        params.append(title)
    if issued is not None:
        update_fields.append("issued = ?")
        params.append(issued)
    if issue is not None:
        update_fields.append("issue = ?")
        params.append(issue)
    if section_number is not None:
        update_fields.append("section_number = ?")
        params.append(section_number)
    if section_name is not None:
        update_fields.append("section_name = ?")
        params.append(section_name)
    if pdf_link is not None:
        update_fields.append("pdf_link = ?")
        params.append(pdf_link)
    if notes is not None:
        update_fields.append("notes = ?")
        params.append(notes)
    if img_path is not None:
        update_fields.append("img_path = ?")
        params.append(img_path)
    if ocr_status is not None:
        update_fields.append("ocr_status = ?")
        params.append(ocr_status)

    if not update_fields:
        return False  # 无更新字段

    # 拼接SQL语句
    sql = f"""
        UPDATE paper_section_info 
        SET {', '.join(update_fields)} 
        WHERE id = ?
    """
    params.append(section_id)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    conn.commit()
    affected_rows = cursor.rowcount
    conn.close()

    return affected_rows > 0


def get_paper_section_by_id(section_id):
    """
    根据ID查询报纸版次详情

    参数:
        section_id: 版次信息ID

    返回:
        版次信息字典，未找到返回None
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, base_id, title, issued, issue, section_number, 
               section_name, pdf_link, notes, img_path
        FROM paper_section_info 
        WHERE id = ?
    """, (section_id,))

    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            'id': row['id'],
            'base_id': row['base_id'],
            'title': row['title'],
            'issued': row['issued'],
            'issue': row['issue'],
            'section_number': row['section_number'],
            'section_name': row['section_name'],
            'pdf_link': row['pdf_link'],
            'notes': row['notes'],
            'img_path': row['img_path']
        }
    return None


def get_paper_section_list_by_base_id(base_id):
    """
    根据base_id查询报纸版次列表

    参数:
        base_id: 关联的paper_base_info表ID

    返回:
        版次信息列表，每个元素为字典
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, base_id, title, issued, issue, section_number, 
               section_name, pdf_link, notes, img_path
        FROM paper_section_info 
        WHERE base_id = ?
    """, (base_id,))

    rows = cursor.fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            'id': row['id'],
            'base_id': row['base_id'],
            'title': row['title'],
            'issued': row['issued'],
            'issue': row['issue'],
            'section_number': row['section_number'],
            'section_name': row['section_name'],
            'pdf_link': row['pdf_link'],
            'notes': row['notes'],
            'img_path': row['img_path']
        })
    return result


def delete_paper_sectioninfo_by_id(id):
    """
    根据 ID 删除 paper_base_info 表中的数据

    参数:
        id: 要删除的数据 ID

    返回:
        bool: 删除成功返回 True，失败返回 False
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 先检查数据是否存在
        cursor.execute('SELECT id FROM paper_section_info WHERE id = ?', (id,))
        if not cursor.fetchone():
            conn.close()
            return False

        # 执行删除操作
        cursor.execute('DELETE FROM paper_section_info WHERE id = ?', (id,))
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"删除数据失败: {e}")
        return False
    finally:
        conn.close()


def save_paper_textgroup_info(section_id, text_number=None, column=None,
                               overline=None, headline=None, subheadline=None,
                               subheading=None, body=None, head_all_position=None,
                               text_position=None, contributor=None, other_position=None,
                               column_position=None, overline_position=None,
                               headline_position=None, subheadline_position=None,
                               subheading_position=None, body_position=None,
                               contributorPosition=None, ocr_status=None):
    """
    保存报纸文本信息到 paper_textgroup_info 表

    参数:
        section_id: 版次ID，对应paper_section_info表的id（必填）
        text_number: 文本编目号
        column: 栏目
        overline: 引题
        headline: 标题
        subheadline: 副题
        subheading: 小标题
        body: 正文
        head_all_position: 标题整体坐标
        text_position: 篇目坐标，本篇内容整体坐标
        contributor: 责任者名称
        other_position: 内截坐标
        column_position: 栏目坐标（字坐标）
        overline_position: 引题坐标（字坐标）
        headline_position: 标题坐标
        subheadline_position: 副题坐标
        subheading_position: 小标题坐标
        body_position: 正文坐标
        contributorPosition: 责任者名称坐标
        ocr_status: 0未ocr，1ocr中，2已ocr（默认0）

    返回:
        int: 插入记录的主键id值
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO paper_textgroup_info (
            section_id, text_number, "column", overline, headline,
            subheadline, subheading, body, head_all_position,
            text_position, contributor, other_position,
            column_position, overline_position, headline_position,
            subheadline_position, subheading_position, body_position,
            contributorPosition, ocr_status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (section_id, text_number, column, overline, headline,
          subheadline, subheading, body, head_all_position,
          text_position, contributor, other_position,
          column_position, overline_position, headline_position,
          subheadline_position, subheading_position, body_position,
          contributorPosition, ocr_status))

    new_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return new_id


def update_paper_textgroup_info(textgroup_id, text_number=None, column=None,
                                overline=None, headline=None, subheadline=None,
                                subheading=None, body=None, head_all_position=None,
                                text_position=None, contributor=None, other_position=None,
                                column_position=None, overline_position=None,
                                headline_position=None, subheadline_position=None,
                                subheading_position=None, body_position=None,
                                contributorPosition=None, ocr_status=None):
    """
    修改报纸文本信息

    参数:
        textgroup_id: 文本组ID，对应paper_textgroup_info表的id（必填）
        text_number: 文本编目号
        column: 栏目
        overline: 引题
        headline: 标题
        subheadline: 副题
        subheading: 小标题
        body: 正文
        head_all_position: 标题整体坐标
        text_position: 篇目坐标，本篇内容整体坐标
        contributor: 责任者名称
        other_position: 内截坐标
        column_position: 栏目坐标（字坐标）
        overline_position: 引题坐标（字坐标）
        headline_position: 标题坐标
        subheadline_position: 副题坐标
        subheading_position: 小标题坐标
        body_position: 正文坐标
        contributorPosition: 责任者名称坐标
        ocr_status: 0未ocr，1ocr中，2已ocr

    返回:
        bool: 修改成功返回 True，无字段更新或记录不存在返回 False
    """
    update_fields = []
    params = []

    if text_number is not None:
        update_fields.append("text_number = ?")
        params.append(text_number)
    if column is not None:
        update_fields.append('"column" = ?')
        params.append(column)
    if overline is not None:
        update_fields.append("overline = ?")
        params.append(overline)
    if headline is not None:
        update_fields.append("headline = ?")
        params.append(headline)
    if subheadline is not None:
        update_fields.append("subheadline = ?")
        params.append(subheadline)
    if subheading is not None:
        update_fields.append("subheading = ?")
        params.append(subheading)
    if body is not None:
        update_fields.append("body = ?")
        params.append(body)
    if head_all_position is not None:
        update_fields.append("head_all_position = ?")
        params.append(head_all_position)
    if text_position is not None:
        update_fields.append("text_position = ?")
        params.append(text_position)
    if contributor is not None:
        update_fields.append("contributor = ?")
        params.append(contributor)
    if other_position is not None:
        update_fields.append("other_position = ?")
        params.append(other_position)
    if column_position is not None:
        update_fields.append("column_position = ?")
        params.append(column_position)
    if overline_position is not None:
        update_fields.append("overline_position = ?")
        params.append(overline_position)
    if headline_position is not None:
        update_fields.append("headline_position = ?")
        params.append(headline_position)
    if subheadline_position is not None:
        update_fields.append("subheadline_position = ?")
        params.append(subheadline_position)
    if subheading_position is not None:
        update_fields.append("subheading_position = ?")
        params.append(subheading_position)
    if body_position is not None:
        update_fields.append("body_position = ?")
        params.append(body_position)
    if contributorPosition is not None:
        update_fields.append("contributorPosition = ?")
        params.append(contributorPosition)
    if ocr_status is not None:
        update_fields.append("ocr_status = ?")
        params.append(ocr_status)

    if not update_fields:
        return False

    sql = f"""
        UPDATE paper_textgroup_info 
        SET {', '.join(update_fields)} 
        WHERE id = ?
    """
    params.append(textgroup_id)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    conn.commit()
    affected_rows = cursor.rowcount
    conn.close()

    return affected_rows > 0


def save_paper_text_content_info(textgroup_id, text_number=None, text_position=None,
                                 text_content=None, json_path=None, ocr_status=None):
    """
    保存报纸文本内容信息到 paper_text_content_info 表

    参数:
        textgroup_id: 文本组ID，对应paper_textgroup_info表的id（必填）
        text_number: 文本序号
        text_position: 文本坐标
        text_content: 文本内容
        json_path: 正文json文件路径
        ocr_status: 0未ocr，1ocr中，2已ocr（默认0）

    返回:
        int: 插入记录的主键id值
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO paper_text_content_info (
            textgroup_id, text_number, text_position,
            text_content, json_path, ocr_status
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (textgroup_id, text_number, text_position,
          text_content, json_path, ocr_status))

    new_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return new_id


def update_paper_text_content_info(content_id, text_number=None, text_position=None,
                                   text_content=None, json_path=None, ocr_status=None):
    """
    修改报纸文本内容信息

    参数:
        content_id: 文本内容ID，对应paper_text_content_info表的id（必填）
        text_number: 文本序号
        text_position: 文本坐标
        text_content: 文本内容
        json_path: 正文json文件路径
        ocr_status: 0未ocr，1ocr中，2已ocr

    返回:
        bool: 修改成功返回 True，无字段更新或记录不存在返回 False
    """
    update_fields = []
    params = []

    if text_number is not None:
        update_fields.append("text_number = ?")
        params.append(text_number)
    if text_position is not None:
        update_fields.append("text_position = ?")
        params.append(text_position)
    if text_content is not None:
        update_fields.append("text_content = ?")
        params.append(text_content)
    if json_path is not None:
        update_fields.append("json_path = ?")
        params.append(json_path)
    if ocr_status is not None:
        update_fields.append("ocr_status = ?")
        params.append(ocr_status)

    if not update_fields:
        return False

    sql = f"""
        UPDATE paper_text_content_info 
        SET {', '.join(update_fields)} 
        WHERE id = ?
    """
    params.append(content_id)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    conn.commit()
    affected_rows = cursor.rowcount
    conn.close()

    return affected_rows > 0


def save_paper_attachment_image_info(textgroup_id, image_number=None, image_position=None):
    """
    保存报纸附图信息到 paper_attachment_image_info 表

    参数:
        textgroup_id: 文本组ID，对应paper_textgroup_info表的id（必填）
        image_number: 附图号
        image_position: 附图坐标

    返回:
        int: 插入记录的主键id值
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO paper_attachment_image_info (
            textgroup_id, image_number, image_position
        ) VALUES (?, ?, ?)
    """, (textgroup_id, image_number, image_position))

    new_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return new_id


def update_paper_attachment_image_info(image_id, image_number=None, image_position=None):
    """
    修改报纸附图信息

    参数:
        image_id: 附图ID，对应paper_attachment_image_info表的id（必填）
        image_number: 附图号
        image_position: 附图坐标

    返回:
        bool: 修改成功返回 True，无字段更新或记录不存在返回 False
    """
    update_fields = []
    params = []

    if image_number is not None:
        update_fields.append("image_number = ?")
        params.append(image_number)
    if image_position is not None:
        update_fields.append("image_position = ?")
        params.append(image_position)

    if not update_fields:
        return False

    sql = f"""
        UPDATE paper_attachment_image_info 
        SET {', '.join(update_fields)} 
        WHERE id = ?
    """
    params.append(image_id)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    conn.commit()
    affected_rows = cursor.rowcount
    conn.close()

    return affected_rows > 0

