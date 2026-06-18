"""
pytest 全局配置文件
定义共享的 fixtures 和钩子
"""

import pytest
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# 加载环境变量
load_dotenv()

# 数据库配置
DB_URL = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}_test"


@pytest.fixture(scope="session")
def db_engine():
    """创建数据库引擎（会话级别）"""
    engine = create_engine(DB_URL)
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine):
    """创建数据库会话（函数级别，每个测试都会新建和清理）"""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection)()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def api_base_url():
    """API基础URL"""
    return os.getenv('API_BASE_URL', 'http://localhost:8000')


@pytest.fixture
def api_headers():
    """默认API请求头"""
    return {
        'Content-Type': 'application/json',
        'User-Agent': 'RetailPlatformTestClient/1.0'
    }


@pytest.fixture
def test_user_data():
    """测试用户数据"""
    return {
        'user_id': 'test_user_001',
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'Test@1234',
        'phone': '13800138000'
    }


@pytest.fixture
def test_product_data():
    """测试商品数据"""
    return {
        'product_id': 'PROD_001',
        'name': '测试商品',
        'price': 99.99,
        'stock': 100,
        'sku': 'SKU_001'
    }


@pytest.fixture
def test_order_data():
    """测试订单数据"""
    return {
        'order_id': 'ORD_001',
        'user_id': 'test_user_001',
        'total_amount': 99.99,
        'status': 'PENDING',
        'items': [
            {
                'product_id': 'PROD_001',
                'quantity': 1,
                'price': 99.99
            }
        ]
    }


def pytest_configure(config):
    """pytest启动时的配置"""
    print("\n" + "=" * 60)
    print("全渠道智慧零售平台 - 核心业务测试框架")
    print("=" * 60)


def pytest_collection_modifyitems(config, items):
    """修改收集到的测试项"""
    for item in items:
        # 根据文件路径添加标记
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "e2e" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)
