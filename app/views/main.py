from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Role, Setting, AIEngine, ScrapingRule
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import time
import json
import functools

# 定义管理员权限装饰器
def admin_required(f):
    @login_required
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash('您没有权限访问此页面！', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

# 创建蓝图
main = Blueprint('main', __name__)

@main.route('/')
@login_required
def index():
    """主页"""
    # 获取系统设置
    app_name = Setting.query.filter_by(key='app_name').first()
    return render_template('index.html', user=current_user, app_name=app_name.value if app_name else '政企智能舆情分析系统')

@main.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        remember = request.form.get('remember')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.status and check_password_hash(user.password_hash, password):
            # 更新最后登录时间
            user.last_login = datetime.now()
            db.session.commit()
            
            login_user(user, remember=remember)
            flash('登录成功！', 'success')
            return redirect(url_for('main.index'))
        elif user and not user.status:
            flash('账号已被禁用！', 'danger')
        else:
            flash('用户名或密码错误！', 'danger')
    
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    """登出"""
    logout_user()
    flash('已成功登出！', 'success')
    return redirect(url_for('main.login'))

# 用户管理路由
@main.route('/admin/users')
@login_required
def admin_users():
    """用户管理页面"""
    if not current_user.is_admin:
        flash('您没有权限访问此页面！', 'danger')
        return redirect(url_for('main.index'))
    
    users = User.query.all()
    roles = Role.query.all()
    return render_template('admin/users.html', users=users, roles=roles)


@main.route('/admin/user/add', methods=['POST'])
@login_required
def admin_add_user():
    """添加用户"""
    if not current_user.is_admin:
        return jsonify({"status": "error", "message": "权限不足"})
    
    username = request.form['username']
    password = request.form['password']
    role_id = request.form['role_id']
    
    # 检查用户名是否已存在
    if User.query.filter_by(username=username).first():
        return jsonify({"status": "error", "message": "用户名已存在"})
    
    # 创建新用户
    new_user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role_id=role_id
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({"status": "success", "message": "用户添加成功"})


@main.route('/admin/user/edit', methods=['POST'])
@login_required
def admin_edit_user():
    """编辑用户"""
    if not current_user.is_admin:
        return jsonify({"status": "error", "message": "权限不足"})
    
    user_id = request.form['user_id']
    username = request.form['username']
    role_id = request.form['role_id']
    status = request.form.get('status')
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({"status": "error", "message": "用户不存在"})
    
    # 检查用户名是否已被其他用户使用
    existing_user = User.query.filter_by(username=username).first()
    if existing_user and existing_user.id != user.id:
        return jsonify({"status": "error", "message": "用户名已存在"})
    
    user.username = username
    user.role_id = role_id
    user.status = True if status == 'on' else False
    
    db.session.commit()
    
    return jsonify({"status": "success", "message": "用户更新成功"})


@main.route('/admin/user/delete/<int:user_id>', methods=['POST'])
@login_required
def admin_delete_user(user_id):
    """删除用户"""
    if not current_user.is_admin:
        return jsonify({"status": "error", "message": "权限不足"})
    
    if current_user.id == user_id:
        return jsonify({"status": "error", "message": "不能删除自己的账号"})
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({"status": "error", "message": "用户不存在"})
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({"status": "success", "message": "用户删除成功"})





# 系统设置路由
@main.route('/admin/settings')
@login_required
def admin_settings():
    """系统设置页面"""
    if not current_user.is_admin:
        flash('您没有权限访问此页面！', 'danger')
        return redirect(url_for('main.index'))
    
    settings = Setting.query.all()
    # 确保基本设置存在
    app_name = Setting.query.filter_by(key='app_name').first()
    if not app_name:
        app_name = Setting(key='app_name', value='政企智能舆情分析系统', description='应用名称')
        db.session.add(app_name)
        db.session.commit()
    
    return render_template('admin/settings.html', settings=settings)


@main.route('/admin/setting/save', methods=['POST'])
@login_required
def admin_save_setting():
    """保存系统设置"""
    if not current_user.is_admin:
        return jsonify({"status": "error", "message": "权限不足"})
    
    app_name = request.form['app_name']
    
    # 保存应用名称
    setting = Setting.query.filter_by(key='app_name').first()
    if setting:
        setting.value = app_name
    else:
        setting = Setting(key='app_name', value=app_name, description='应用名称')
        db.session.add(setting)
    
    db.session.commit()
    
    return jsonify({"status": "success", "message": "设置保存成功"})



@main.route('/data/collection', methods=['GET', 'POST'])
@login_required
def data_collection():
    """数据采集页面和API"""
    if request.method == 'GET':
        # 获取当前用户的采集结果
        from app.models import CollectionTemp
        collections = CollectionTemp.query.filter_by(collected_by=current_user.id).order_by(CollectionTemp.collected_at.desc()).all()
        return render_template('data_collection.html', collections=collections)
    
    # 处理POST请求
    spider_type = request.form.get('spider_type', 'baidu')
    keyword = request.form.get('keyword', '')
    page = int(request.form.get('page', 1))
    
    try:
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"用户{current_user.id}开始采集数据，爬虫类型：{spider_type}，关键词：{keyword}，页码：{page}")
        
        if spider_type == 'baidu':
            from app.services.spider import BaiduSpider
            spider = BaiduSpider()
            # 百度爬虫需要关键词
            if not keyword:
                logger.warning(f"用户{current_user.id}未输入关键词，采集失败")
                return jsonify({'code': 1, 'msg': '请输入搜索关键词'})
            results = spider.fetch_data(keyword, page)
        elif spider_type == 'xinhua':
            from app.services.spider import XinhuaSpider
            spider = XinhuaSpider()
            # 新华爬虫目前不支持关键词搜索，使用默认关键词
            results = spider.fetch_data(keyword, page)
        else:
            logger.warning(f"用户{current_user.id}使用不支持的爬虫类型：{spider_type}")
            return jsonify({'code': 1, 'msg': '不支持的爬虫类型'})
        
        logger.info(f"用户{current_user.id}采集到{len(results)}条数据")
        
        # 将采集结果保存到临时表
        from app.models import CollectionTemp
        from datetime import datetime
        
        saved_count = 0
        for result in results:
            # 检查是否已存在相同URL的记录
            existing = CollectionTemp.query.filter_by(url=result.get('url'), collected_by=current_user.id).first()
            if not existing:
                # 创建新的临时记录
                temp_item = CollectionTemp(
                    title=result.get('title', ''),
                    content=result.get('summary', '') or '无内容',
                    summary=result.get('summary', ''),
                    source=result.get('source', ''),
                    url=result.get('url', ''),
                    cover=result.get('cover', ''),
                    collected_by=current_user.id
                )
                db.session.add(temp_item)
                saved_count += 1
        
        db.session.commit()
        logger.info(f"用户{current_user.id}成功保存{saved_count}条新记录到临时表")
        
        # 保存成功后，重新查询数据库获取所有数据，包含id字段
        all_collections = CollectionTemp.query.filter_by(collected_by=current_user.id).order_by(CollectionTemp.collected_at.desc()).all()
        
        # 转换为前端需要的格式
        formatted_data = []
        for item in all_collections:
            formatted_data.append({
                'id': item.id,
                'title': item.title,
                'summary': item.summary,
                'content': item.content,
                'cover': item.cover,
                'url': item.url,
                'source': item.source,
                'collected_at': item.collected_at.isoformat(),
                'is_deep_collected': item.is_deep_collected
            })
        
        return jsonify({
            'code': 0, 
            'msg': f'采集成功，新增{saved_count}条记录', 
            'data': formatted_data
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f"用户{current_user.id}采集数据失败：{str(e)}", exc_info=True)
        return jsonify({'code': 1, 'msg': f'采集失败：{str(e)}'})





@main.route('/data/deep-collection', methods=['POST'])
@login_required
def deep_collection():
    """深度采集数据"""
    url = request.form.get('url')
    collection_id = request.form.get('collection_id')
    if not url:
        return jsonify({'code': 1, 'msg': 'URL不能为空'})
    
    try:
        # 这里应该调用实际的深度采集服务
        # 例如：result = spider.deep_crawl(url)
        
        # 模拟深度采集成功，这里应该有实际的内容解析
        time.sleep(1)  # 模拟处理时间
        
        # 假设深度采集得到了完整的内容
        deep_content = f"这是深度采集的完整内容，来源于URL：{url}\n\n包含详细的文章内容、段落、图片等信息..."
        
        # 更新临时表中的记录
        if collection_id:
            from app.models import CollectionTemp
            temp_item = CollectionTemp.query.get(collection_id)
            if temp_item:
                temp_item.content = deep_content
                temp_item.is_deep_collected = True
                db.session.commit()
        
        return jsonify({
            'code': 0,
            'msg': '深度采集成功',
            'data': {
                'url': url,
                'is_deep_collected': True,
                'content': deep_content
            }
        })
    except Exception as e:
        return jsonify({'code': 1, 'msg': f'深度采集失败：{str(e)}'})

@main.route('/data/save-to-warehouse', methods=['POST'])
@login_required
def save_to_warehouse():
    """保存单个采集数据到数据仓库"""
    collection_id = request.form.get('id')
    
    try:
        from app.models import CollectionTemp, DataWarehouse
        from datetime import datetime
        
        # 查找临时数据
        temp_item = CollectionTemp.query.get(collection_id)
        if not temp_item:
            return jsonify({'code': 1, 'msg': '数据不存在'})
        
        # 创建新的仓库数据
        new_warehouse_item = DataWarehouse(
            title=temp_item.title,
            content=temp_item.content,
            source=temp_item.source,
            url=temp_item.url,
            published_at=temp_item.published_at or datetime.now(),
            collected_by=current_user.id  # 添加采集者信息
        )
        
        db.session.add(new_warehouse_item)
        db.session.commit()
        
        return jsonify({'code': 0, 'msg': '保存成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 1, 'msg': f'保存失败：{str(e)}'})

@main.route('/data/warehouse/batch-save', methods=['POST'])
@login_required
@admin_required
def batch_save_to_warehouse():
    """批量保存到数据仓库"""
    collection_ids = request.form.getlist('collection_ids[]')
    if not collection_ids:
        import logging
        logging.getLogger(__name__).warning(f"用户{current_user.id}尝试批量保存到仓库，但未选择数据")
        return jsonify({'code': 1, 'msg': '请选择要保存的数据'})
    
    try:
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"用户{current_user.id}开始批量保存数据到仓库，数量：{len(collection_ids)}")
        
        from app.models import CollectionTemp, DataWarehouse
        saved_count = 0
        
        for collection_id in collection_ids:
            collection = CollectionTemp.query.get(collection_id)
            if not collection:
                logger.warning(f"用户{current_user.id}尝试保存不存在的临时记录：{collection_id}")
                continue
            
            # 检查数据仓库中是否已存在相同URL的记录
            existing = DataWarehouse.query.filter_by(url=collection.url).first()
            if not existing:
                # 创建新的数据仓库记录
                data = DataWarehouse(
                    title=collection.title,
                    content=collection.content,
                    source=collection.source,
                    url=collection.url,
                    published_at=collection.published_at,
                    collected_by=current_user.id
                )
                db.session.add(data)
                saved_count += 1
                
                # 从临时表中删除已保存的数据
                db.session.delete(collection)
        
        db.session.commit()
        logger.info(f"用户{current_user.id}成功批量保存{saved_count}条数据到仓库")
        return jsonify({'code': 0, 'msg': f'成功保存{saved_count}条数据到仓库'})
    except Exception as e:
        db.session.rollback()
        logging.getLogger(__name__).error(f"用户{current_user.id}批量保存数据到仓库失败：{str(e)}", exc_info=True)
        return jsonify({'code': 1, 'msg': f'保存失败：{str(e)}'})

@main.route('/data/clear-collection', methods=['POST'])
@login_required
def clear_collection():
    """清空临时采集数据"""
    try:
        from app.models import CollectionTemp
        
        # 删除当前用户的所有临时采集数据
        CollectionTemp.query.filter_by(collected_by=current_user.id).delete()
        db.session.commit()
        
        return jsonify({'code': 0, 'msg': '清空成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 1, 'msg': f'清空失败：{str(e)}'})

@main.route('/data/warehouse')
@login_required
def data_warehouse():
    """数据仓库管理页面"""
    from app.models import DataWarehouse
    
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    keyword = request.args.get('keyword', '')
    
    # 构建查询
    query = DataWarehouse.query
    
    # 关键词搜索
    if keyword:
        query = query.filter(DataWarehouse.title.contains(keyword) | DataWarehouse.content.contains(keyword))
    
    # 按采集时间倒序排序
    query = query.order_by(DataWarehouse.created_at.desc())
    
    # 获取分页数据
    pagination = query.paginate(page=page, per_page=10)
    topics = pagination
    
    return render_template('data_warehouse.html', topics=topics)

@main.route('/data/warehouse/<int:topic_id>', methods=['PUT'])
@login_required
def update_topic(topic_id):
    """更新仓库数据"""
    from app.models import DataWarehouse
    from datetime import datetime
    
    try:
        # 获取表单数据
        title = request.form.get('title')
        content = request.form.get('content')
        source = request.form.get('source')
        url = request.form.get('url')
        published_at = request.form.get('published_at')
        
        # 验证数据
        if not title or not content:
            return jsonify({'code': 1, 'msg': '标题和内容不能为空'})
        
        # 查找仓库数据
        warehouse_item = DataWarehouse.query.get(topic_id)
        if not warehouse_item:
            return jsonify({'code': 1, 'msg': '数据不存在'})
        
        # 更新数据
        warehouse_item.title = title
        warehouse_item.content = content
        warehouse_item.source = source
        warehouse_item.url = url
        if published_at:
            warehouse_item.published_at = datetime.strptime(published_at, '%Y-%m-%dT%H:%M')
        
        # 保存到数据库
        db.session.commit()
        
        return jsonify({'code': 0, 'msg': '更新成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 1, 'msg': f'更新失败：{str(e)}'})

@main.route('/data/warehouse/<int:topic_id>', methods=['DELETE'])
@login_required
def delete_topic(topic_id):
    """删除仓库数据"""
    from app.models import DataWarehouse
    
    try:
        # 查找仓库数据
        warehouse_item = DataWarehouse.query.get(topic_id)
        if not warehouse_item:
            return jsonify({'code': 1, 'msg': '数据不存在'})
        
        # 删除数据
        db.session.delete(warehouse_item)
        db.session.commit()
        
        return jsonify({'code': 0, 'msg': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 1, 'msg': f'删除失败：{str(e)}'})

@main.route('/data/warehouse/batch-delete', methods=['POST'])
@login_required
def batch_delete_topics():
    """批量删除仓库数据"""
    from app.models import DataWarehouse
    
    try:
        # 获取要删除的ID列表
        ids = request.form.getlist('ids')
        if not ids:
            return jsonify({'code': 1, 'msg': '请选择要删除的数据'})
        
        # 批量删除
        DataWarehouse.query.filter(DataWarehouse.id.in_(ids)).delete(synchronize_session=False)
        db.session.commit()
        
        return jsonify({'code': 0, 'msg': '批量删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 1, 'msg': f'批量删除失败：{str(e)}'})

@main.route('/api/statistics/today-topics')
@login_required
def get_today_topics():
    """获取今日舆情数量"""
    try:
        from app.models import DataWarehouse
        from datetime import datetime, date
        
        today = date.today()
        today_count = DataWarehouse.query.filter(
            db.func.date(DataWarehouse.created_at) == today
        ).count()
        
        return jsonify({'code': 0, 'data': today_count})
    except Exception as e:
        logging.getLogger(__name__).error(f"获取今日舆情数量失败：{str(e)}", exc_info=True)
        return jsonify({'code': 1, 'msg': f'获取数据失败：{str(e)}'})

@main.route('/api/statistics/sentiment-distribution')
@login_required
def get_sentiment_distribution():
    """获取情感分布统计"""
    try:
        from app.models import DataWarehouse
        
        # 这里假设sentiment字段存在且有值，实际项目中可能需要根据实际情况调整
        # 由于当前模型中DataWarehouse没有sentiment字段，这里使用固定数据作为示例
        distribution = {
            'positive': 45,
            'neutral': 30,
            'negative': 25
        }
        
        return jsonify({'code': 0, 'data': distribution})
    except Exception as e:
        logging.getLogger(__name__).error(f"获取情感分布失败：{str(e)}", exc_info=True)
        return jsonify({'code': 1, 'msg': f'获取数据失败：{str(e)}'})

@main.route('/api/statistics/hot-keywords')
@login_required
def get_hot_keywords():
    """获取热门关键词"""
    try:
        # 这里需要实现关键词提取和统计功能
        # 由于当前项目中没有现成的关键词提取功能，这里使用固定数据作为示例
        hot_keywords = [
            {'word': '疫情', 'count': 128},
            {'word': '经济', 'count': 96},
            {'word': '政策', 'count': 85},
            {'word': '科技', 'count': 72},
            {'word': '教育', 'count': 64}
        ]
        
        return jsonify({'code': 0, 'data': hot_keywords})
    except Exception as e:
        logging.getLogger(__name__).error(f"获取热门关键词失败：{str(e)}", exc_info=True)
        return jsonify({'code': 1, 'msg': f'获取数据失败：{str(e)}'})

@main.route('/data/warehouse/ai-analysis', methods=['POST'])
@login_required
def ai_analysis():
    """AI解析分析（预留接口）"""
    try:
        # 获取要分析的ID列表
        ids = request.form.getlist('ids[]')
        if not ids:
            return jsonify({'code': 1, 'msg': '请选择要分析的数据'})
        
        # 这里将在后期实现AI分析功能
        # 目前仅返回成功信息
        
        return jsonify({'code': 0, 'msg': 'AI分析功能开发中，敬请期待'})
    except Exception as e:
        logging.getLogger(__name__).error(f"AI分析失败：{str(e)}", exc_info=True)
        return jsonify({'code': 1, 'msg': f'分析失败：{str(e)}'})


# 缓存app_name，避免每次请求都查询数据库
APP_NAME_CACHE = None
APP_NAME_CACHE_TIME = None
CACHE_TIMEOUT = 3600  # 缓存有效期，单位：秒

def parse_request_headers(headers_str):
    """
    解析请求头字符串并转换为JSON格式
    :param headers_str: 原始请求头字符串
    :return: JSON格式的请求头字符串
    """
    if not headers_str:
        return None
    
    try:
        # 尝试直接解析为JSON
        json.loads(headers_str)
        return headers_str
    except json.JSONDecodeError:
        # 否则解析为键值对格式
        headers_dict = {}
        lines = headers_str.strip().split('\n')
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                headers_dict[key.strip()] = value.strip()
        return json.dumps(headers_dict, ensure_ascii=False)

# 采集规则管理路由
@main.route('/admin/scraping_rules')
@login_required
@admin_required
def admin_scraping_rules():
    """采集规则管理页面"""
    if request.method == 'GET':
        # 获取所有采集规则
        rules = ScrapingRule.query.all()
        
        # 将规则对象转换为可JSON序列化的字典列表
        rules_dict = []
        for rule in rules:
            rules_dict.append({
                'id': rule.id,
                'site_name': rule.site_name,
                'site_url': rule.site_url,
                'title_xpath': rule.title_xpath,
                'content_xpath': rule.content_xpath,
                'request_headers': rule.request_headers,
                'description': rule.description,
                'status': rule.status,
                'created_at': rule.created_at.strftime('%Y-%m-%d %H:%M:%S') if rule.created_at else '',
                'updated_at': rule.updated_at.strftime('%Y-%m-%d %H:%M:%S') if rule.updated_at else ''
            })
            
        return render_template('admin/scraping_rules.html', rules=rules_dict)

@main.route('/admin/add_scraping_rule', methods=['POST'])
@admin_required
def admin_add_scraping_rule():
    """添加采集规则"""
    try:
        # 获取表单数据
        site_name = request.form.get('site_name')
        site_url = request.form.get('site_url')
        title_xpath = request.form.get('title_xpath')
        content_xpath = request.form.get('content_xpath')
        request_headers = parse_request_headers(request.form.get('request_headers'))
        description = request.form.get('description')
        status = request.form.get('status') == 'on'  # 转换为布尔值

        # 验证必填字段
        if not site_name or not site_url or not title_xpath or not content_xpath:
            return jsonify({'success': False, 'message': '站点名称、URL、标题XPath和内容XPath不能为空'})

        # 检查站点名称是否已存在
        existing_rule = ScrapingRule.query.filter_by(site_name=site_name).first()
        if existing_rule:
            return jsonify({'success': False, 'message': '该站点名称已存在'})

        # 创建新采集规则
        new_rule = ScrapingRule(
            site_name=site_name,
            site_url=site_url,
            title_xpath=title_xpath,
            content_xpath=content_xpath,
            request_headers=request_headers,
            description=description,
            status=status
        )

        # 保存到数据库
        db.session.add(new_rule)
        db.session.commit()

        return jsonify({'success': True, 'message': '采集规则添加成功'})
    except Exception as e:
        db.session.rollback()
        import logging
        logging.getLogger(__name__).error(f'添加采集规则失败: {str(e)}')
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'})

@main.route('/admin/edit_scraping_rule/<int:rule_id>', methods=['GET'])
@admin_required
def admin_edit_scraping_rule(rule_id):
    """获取采集规则数据用于编辑"""
    try:
        # 查询采集规则
        rule = ScrapingRule.query.get_or_404(rule_id)
        
        # 返回JSON数据
        return jsonify({
            'success': True,
            'data': {
                'id': rule.id,
                'site_name': rule.site_name,
                'site_url': rule.site_url,
                'title_xpath': rule.title_xpath,
                'content_xpath': rule.content_xpath,
                'request_headers': rule.request_headers,
                'description': rule.description,
                'status': rule.status
            }
        })
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f'获取采集规则数据失败: {str(e)}')
        return jsonify({'success': False, 'message': f'获取失败: {str(e)}'})

@main.route('/admin/update_scraping_rule/<int:rule_id>', methods=['POST'])
@admin_required
def admin_update_scraping_rule(rule_id):
    """更新采集规则"""
    try:
        # 查询采集规则
        rule = ScrapingRule.query.get_or_404(rule_id)

        # 获取表单数据
        site_name = request.form.get('site_name')
        site_url = request.form.get('site_url')
        title_xpath = request.form.get('title_xpath')
        content_xpath = request.form.get('content_xpath')
        request_headers = parse_request_headers(request.form.get('request_headers'))
        description = request.form.get('description')
        status = request.form.get('status') == 'on'  # 转换为布尔值

        # 验证必填字段
        if not site_name or not site_url or not title_xpath or not content_xpath:
            return jsonify({'success': False, 'message': '站点名称、URL、标题XPath和内容XPath不能为空'})

        # 检查站点名称是否已存在（排除当前规则）
        existing_rule = ScrapingRule.query.filter_by(site_name=site_name).filter(ScrapingRule.id != rule_id).first()
        if existing_rule:
            return jsonify({'success': False, 'message': '该站点名称已存在'})

        # 更新采集规则
        rule.site_name = site_name
        rule.site_url = site_url
        rule.title_xpath = title_xpath
        rule.content_xpath = content_xpath
        rule.request_headers = request_headers
        rule.description = description
        rule.status = status
        from datetime import datetime
        rule.updated_at = datetime.utcnow()

        # 保存到数据库
        db.session.commit()

        return jsonify({'success': True, 'message': '采集规则更新成功'})
    except Exception as e:
        db.session.rollback()
        import logging
        logging.getLogger(__name__).error(f'更新采集规则失败: {str(e)}')
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'})

@main.route('/admin/delete_scraping_rule/<int:rule_id>', methods=['POST'])
@admin_required
def admin_delete_scraping_rule(rule_id):
    """删除采集规则"""
    try:
        # 查询采集规则
        rule = ScrapingRule.query.get_or_404(rule_id)

        # 删除采集规则
        db.session.delete(rule)
        db.session.commit()

        return jsonify({'success': True, 'message': '采集规则删除成功'})
    except Exception as e:
        db.session.rollback()
        import logging
        logging.getLogger(__name__).error(f'删除采集规则失败: {str(e)}')
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

@main.route('/admin/ai-engines')
@login_required
@admin_required
def admin_ai_engines():
    """AI引擎管理页面"""
    from app.models import AIEngine
    engines = AIEngine.query.all()
    return render_template('admin/ai_engines.html', engines=engines)

@main.route('/admin/ai-engine/add', methods=['POST'])
@login_required
@admin_required
def admin_add_ai_engine():
    """添加AI引擎"""
    from app.models import AIEngine
    
    try:
        name = request.form['name']
        api_url = request.form['api_url']
        api_key = request.form['api_key']
        model_name = request.form['model_name']
        description = request.form.get('description', '')
        status = request.form.get('status') == 'on'
        
        # 检查名称是否已存在
        if AIEngine.query.filter_by(name=name).first():
            return jsonify({'code': 1, 'msg': '服务商名称已存在'})
        
        # 创建新AI引擎
        new_engine = AIEngine(
            name=name,
            api_url=api_url,
            api_key=api_key,
            model_name=model_name,
            description=description,
            status=status
        )
        
        db.session.add(new_engine)
        db.session.commit()
        
        return jsonify({'code': 0, 'msg': 'AI引擎添加成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 1, 'msg': f'添加失败：{str(e)}'})

@main.route('/admin/ai-engine/edit/<int:engine_id>', methods=['POST'])
@login_required
@admin_required
def admin_edit_ai_engine(engine_id):
    """编辑AI引擎"""
    from app.models import AIEngine
    
    try:
        engine = AIEngine.query.get_or_404(engine_id)
        
        name = request.form['name']
        api_url = request.form['api_url']
        api_key = request.form['api_key']
        model_name = request.form['model_name']
        description = request.form.get('description', '')
        status = request.form.get('status') == 'on'
        
        # 检查名称是否已被其他引擎使用
        existing = AIEngine.query.filter_by(name=name).first()
        if existing and existing.id != engine_id:
            return jsonify({'code': 1, 'msg': '服务商名称已存在'})
        
        # 更新引擎信息
        engine.name = name
        engine.api_url = api_url
        engine.api_key = api_key
        engine.model_name = model_name
        engine.description = description
        engine.status = status
        
        db.session.commit()
        
        return jsonify({'code': 0, 'msg': 'AI引擎更新成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 1, 'msg': f'更新失败：{str(e)}'})

@main.route('/admin/ai-engine/delete/<int:engine_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_ai_engine(engine_id):
    """删除AI引擎"""
    from app.models import AIEngine
    
    try:
        engine = AIEngine.query.get_or_404(engine_id)
        db.session.delete(engine)
        db.session.commit()
        
        return jsonify({'code': 0, 'msg': 'AI引擎删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 1, 'msg': f'删除失败：{str(e)}'})

@main.route('/ai/chat')
@login_required
def ai_chat():
    """AI对话页面"""
    from app.models import AIEngine
    engines = AIEngine.query.filter_by(status=True).all()
    return render_template('ai/chat.html', engines=engines)

@main.route('/ai/chat/send', methods=['POST'])
@login_required
def ai_chat_send():
    """发送AI对话请求"""
    from app.services.ai_engine import AIEngineService
    
    try:
        engine_id = int(request.form['engine_id'])
        messages = json.loads(request.form['messages'])
        temperature = float(request.form.get('temperature', 0.7))
        max_tokens = int(request.form.get('max_tokens', 1000))
        
        # 调用AI引擎
        result = AIEngineService.call_engine(engine_id, messages, temperature, max_tokens)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': f'请求失败：{str(e)}'})

@main.context_processor
def inject_app_name():
    """上下文处理器，全局注入app_name变量"""
    global APP_NAME_CACHE, APP_NAME_CACHE_TIME
    from datetime import datetime
    
    # 检查缓存是否存在且未过期
    current_time = datetime.utcnow()
    if APP_NAME_CACHE and APP_NAME_CACHE_TIME:
        time_diff = (current_time - APP_NAME_CACHE_TIME).total_seconds()
        if time_diff < CACHE_TIMEOUT:
            return dict(app_name=APP_NAME_CACHE)
    
    # 缓存不存在或已过期，重新查询数据库
    app_name = Setting.query.filter_by(key='app_name').first()
    APP_NAME_CACHE = app_name.value if app_name else '政企智能舆情分析系统'
    APP_NAME_CACHE_TIME = current_time
    
    return dict(app_name=APP_NAME_CACHE)

