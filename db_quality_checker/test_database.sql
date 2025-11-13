-- 测试数据库 SQL 脚本
-- 用于演示数据库质量检查工具的功能

-- 创建测试数据库
CREATE DATABASE IF NOT EXISTS test_quality_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE test_quality_db;

-- ============================================================================
-- 好的示例：注释完整的表
-- ============================================================================

-- 示例1：用户表（良好的注释示例）
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID，主键自增',
    username VARCHAR(50) NOT NULL COMMENT '用户名，唯一标识',
    email VARCHAR(100) NOT NULL COMMENT '电子邮箱地址',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希值（bcrypt加密）',
    status TINYINT NOT NULL DEFAULT 0 COMMENT '账户状态: 0-待激活,1-正常,2-禁用,3-已删除',
    user_type TINYINT NOT NULL DEFAULT 1 COMMENT '用户类型: 1-普通用户,2-VIP用户,3-企业用户',
    is_verified TINYINT NOT NULL DEFAULT 0 COMMENT '是否已验证邮箱: 0-未验证,1-已验证',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) COMMENT='用户表，存储系统用户的基本信息和状态';

-- 示例2：订单表（良好的注释示例）
CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '订单ID',
    order_no VARCHAR(32) NOT NULL COMMENT '订单号，格式：yyyyMMddHHmmss+随机数',
    user_id INT NOT NULL COMMENT '用户ID，关联users表',
    total_amount DECIMAL(10, 2) NOT NULL COMMENT '订单总金额（元）',
    order_status TINYINT NOT NULL DEFAULT 0 COMMENT '订单状态: 0-待支付,1-已支付,2-配送中,3-已完成,4-已取消,5-已退款',
    payment_method TINYINT COMMENT '支付方式: 1-支付宝,2-微信,3-银行卡',
    shipping_address TEXT COMMENT '收货地址（JSON格式）',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '下单时间',
    paid_at TIMESTAMP NULL COMMENT '支付时间',
    completed_at TIMESTAMP NULL COMMENT '完成时间',
    INDEX idx_user_id (user_id),
    INDEX idx_order_status (order_status),
    INDEX idx_created_at (created_at)
) COMMENT='订单表，记录用户的订单信息和状态流转';

-- ============================================================================
-- 差的示例：注释不完整或缺失的表
-- ============================================================================

-- 示例3：产品表（缺少表注释）
CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '产品ID',
    product_name VARCHAR(200) NOT NULL,  -- 缺少注释！
    description TEXT,  -- 缺少注释！
    price DECIMAL(10, 2) NOT NULL,  -- 缺少注释！
    stock_quantity INT NOT NULL DEFAULT 0 COMMENT '库存数量',
    product_status TINYINT NOT NULL DEFAULT 1 COMMENT '产品状态',  -- 缺少枚举值说明！
    is_featured TINYINT DEFAULT 0,  -- 缺少注释！
    category_id INT,  -- 缺少注释！
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
);  -- 缺少表注释！

-- 示例4：评论表（部分字段缺少注释）
CREATE TABLE comments (
    id INT AUTO_INCREMENT PRIMARY KEY,  -- 缺少注释！
    user_id INT NOT NULL COMMENT '用户ID',
    product_id INT NOT NULL COMMENT '产品ID',
    content TEXT NOT NULL,  -- 缺少注释！
    rating TINYINT,  -- 缺少注释！
    comment_status TINYINT NOT NULL DEFAULT 0 COMMENT '审核状态',  -- 缺少枚举值说明！
    reply_count INT DEFAULT 0,  -- 缺少注释！
    like_count INT DEFAULT 0,  -- 缺少注释！
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- 缺少注释！
    updated_at TIMESTAMP NULL
);  -- 缺少表注释！

-- 示例5：分类表（注释质量差）
CREATE TABLE categories (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT 'id',  -- 低质量注释：与字段名相同
    name VARCHAR(50) NOT NULL COMMENT 'name',  -- 低质量注释：与字段名相同
    parent_id INT COMMENT '父',  -- 注释过短
    sort_order INT COMMENT '序',  -- 注释过短
    is_active TINYINT DEFAULT 1 COMMENT '是否',  -- 缺少枚举值说明！
    status TINYINT COMMENT '状态'  -- 缺少枚举值说明！
) COMMENT='类别';  -- 注释过短

-- 示例6：完全没有注释的表
CREATE TABLE logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action_type VARCHAR(50),
    action_detail TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 示例7：配置表（缺少状态字段的枚举说明）
CREATE TABLE system_config (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '配置ID',
    config_key VARCHAR(100) NOT NULL COMMENT '配置键名',
    config_value TEXT COMMENT '配置值',
    config_type TINYINT NOT NULL DEFAULT 1 COMMENT '配置类型',  -- 缺少枚举值说明！
    is_system TINYINT NOT NULL DEFAULT 0 COMMENT '是否系统配置',  -- 缺少枚举值说明！
    status_flag TINYINT NOT NULL DEFAULT 1 COMMENT '状态标志',  -- 缺少枚举值说明！
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) COMMENT='系统配置表';

-- 示例8：通知表（混合质量）
CREATE TABLE notifications (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '通知ID',
    user_id INT NOT NULL COMMENT '接收用户ID',
    title VARCHAR(200) NOT NULL COMMENT '通知标题',
    content TEXT COMMENT '通知内容',
    notification_type TINYINT NOT NULL COMMENT '通知类型: 1-系统通知,2-订单通知,3-活动通知',  -- 好的枚举说明
    read_state TINYINT NOT NULL DEFAULT 0 COMMENT '读取状态',  -- 缺少枚举值说明！
    priority_level TINYINT DEFAULT 1 COMMENT '优先级',  -- 缺少枚举值说明！
    is_deleted TINYINT DEFAULT 0,  -- 缺少注释！
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    read_at TIMESTAMP NULL COMMENT '阅读时间'
) COMMENT='用户通知表，记录系统发送给用户的各类通知信息';

-- ============================================================================
-- 查询测试数据
-- ============================================================================

-- 查看所有表
SHOW TABLES;

-- 查看表结构示例
SHOW CREATE TABLE users;
SHOW CREATE TABLE products;

-- 查询表的列信息
SELECT
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE,
    COLUMN_COMMENT
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = 'test_quality_db'
ORDER BY TABLE_NAME, ORDINAL_POSITION;
