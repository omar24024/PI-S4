-- ============================================================
-- FakeGuard - Script SQL CORRIGÉ (compatible WampServer)
-- INSTRUCTIONS :
--   1. Ouvrez phpMyAdmin → cliquez sur "fakeguard_db" à gauche
--   2. Cliquez sur l'onglet "SQL"
--   3. Collez ce script et cliquez "Exécuter"
-- ============================================================

USE fakeguard_db;

-- ============================================================
-- TABLE : Utilisateurs administrateurs
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    email           VARCHAR(100) NOT NULL UNIQUE,
    username        VARCHAR(50)  NOT NULL UNIQUE,
    full_name       VARCHAR(100) NOT NULL DEFAULT '',
    password        VARCHAR(100) NOT NULL,
    role            ENUM('superadmin','admin','analyst','viewer') DEFAULT 'analyst',
    is_active       TINYINT(1) DEFAULT 1,
    is_staff        TINYINT(1) DEFAULT 0,
    is_superuser    TINYINT(1) DEFAULT 0,
    date_joined     DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login      DATETIME NULL,
    last_login_ip   VARCHAR(39) NULL,
    profile_image   VARCHAR(100) NULL,
    INDEX idx_email (email),
    INDEX idx_role  (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- TABLE : Journal d'activité
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_activity_logs (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NULL,
    action      ENUM('login','logout','analyze','collect','export','delete') NOT NULL,
    description TEXT NOT NULL,
    ip_address  VARCHAR(39) NULL,
    timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP,
    metadata    JSON,
    FOREIGN KEY (user_id) REFERENCES fg_users(id) ON DELETE SET NULL,
    INDEX idx_user_timestamp (user_id, timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- TABLE : Catégories de contenus nocifs
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_categories (
    id                          INT AUTO_INCREMENT PRIMARY KEY,
    `key`                       VARCHAR(30) NOT NULL UNIQUE,
    name                        VARCHAR(100) NOT NULL,
    description                 TEXT,
    severity                    ENUM('low','medium','high','critical') DEFAULT 'medium',
    color_hex                   VARCHAR(7) DEFAULT '#3B82F6',
    icon                        VARCHAR(50) DEFAULT 'alert-circle',
    is_active                   TINYINT(1) DEFAULT 1,
    mauritanian_law_reference   TEXT,
    facebook_policy_reference   TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- TABLE : Contenus collectés
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_collected_contents (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    platform            ENUM('facebook','tiktok','twitter','manual') DEFAULT 'facebook',
    content_type        ENUM('post','comment','video','image','audio','live','story','reel') DEFAULT 'post',
    content_url         VARCHAR(100) NOT NULL,
    post_id             VARCHAR(100) DEFAULT '',
    text_content        LONGTEXT NOT NULL,
    original_language   VARCHAR(10) DEFAULT 'unknown',
    account_name        VARCHAR(100) NOT NULL,
    account_id          VARCHAR(100) DEFAULT '',
    account_url         VARCHAR(100) DEFAULT '',
    account_followers   INT NULL,
    published_at        DATETIME NULL,
    collected_at        DATETIME DEFAULT CURRENT_TIMESTAMP,
    link_status         ENUM('active','deleted','inaccessible','restricted','unknown') DEFAULT 'unknown',
    link_checked_at     DATETIME NULL,
    likes_count         INT DEFAULT 0,
    shares_count        INT DEFAULT 0,
    comments_count      INT DEFAULT 0,
    reactions_count     INT DEFAULT 0,
    search_keywords     VARCHAR(100) DEFAULT '',
    collected_by_id     INT NULL,
    raw_data            JSON,
    FOREIGN KEY (collected_by_id) REFERENCES fg_users(id) ON DELETE SET NULL,
    INDEX idx_platform_date     (platform, collected_at),
    INDEX idx_account           (account_name),
    INDEX idx_link_status       (link_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- TABLE : Commentaires des contenus
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_content_comments (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    content_id      INT NOT NULL,
    comment_id      VARCHAR(100) DEFAULT '',
    author_name     VARCHAR(100) NOT NULL,
    text            TEXT NOT NULL,
    published_at    DATETIME NULL,
    likes_count     INT DEFAULT 0,
    FOREIGN KEY (content_id) REFERENCES fg_collected_contents(id) ON DELETE CASCADE,
    INDEX idx_content (content_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- TABLE : Résultats d'analyse IA
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_analysis_results (
    id                              INT AUTO_INCREMENT PRIMARY KEY,
    content_id                      INT NOT NULL UNIQUE,
    predicted_category_id           INT NULL,
    confidence_score                FLOAT NOT NULL DEFAULT 0.0,
    status                          ENUM('pending','processing','completed','failed','requires_review') DEFAULT 'pending',
    scores_breakdown                JSON,
    detected_keywords               JSON,
    model_used                      VARCHAR(100) DEFAULT '',
    model_version                   VARCHAR(50)  DEFAULT '',
    analyzed_at                     DATETIME DEFAULT CURRENT_TIMESTAMP,
    analysis_duration_ms            INT NULL,
    human_validation                ENUM('pending','confirmed','rejected','escalated') DEFAULT 'pending',
    validated_by_id                 INT NULL,
    validated_at                    DATETIME NULL,
    validation_notes                TEXT DEFAULT '',
    applicable_mauritanian_law      TEXT DEFAULT '',
    applicable_facebook_policy      TEXT DEFAULT '',
    is_flagged                      TINYINT(1) DEFAULT 0,
    flagged_by_id                   INT NULL,
    FOREIGN KEY (content_id)            REFERENCES fg_collected_contents(id) ON DELETE CASCADE,
    FOREIGN KEY (predicted_category_id) REFERENCES fg_categories(id) ON DELETE SET NULL,
    FOREIGN KEY (validated_by_id)       REFERENCES fg_users(id) ON DELETE SET NULL,
    FOREIGN KEY (flagged_by_id)         REFERENCES fg_users(id) ON DELETE SET NULL,
    INDEX idx_status        (status),
    INDEX idx_category      (predicted_category_id),
    INDEX idx_confidence    (confidence_score),
    INDEX idx_flagged       (is_flagged),
    INDEX idx_analyzed_at   (analyzed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- TABLE : Jobs de collecte Apify
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_collection_jobs (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    apify_run_id    VARCHAR(100) DEFAULT '',
    keywords        JSON,
    platform        VARCHAR(20) DEFAULT 'facebook',
    max_posts       INT DEFAULT 50,
    status          ENUM('queued','running','completed','failed','cancelled') DEFAULT 'queued',
    started_by_id   INT NULL,
    started_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at    DATETIME NULL,
    posts_collected INT DEFAULT 0,
    error_message   TEXT DEFAULT '',
    FOREIGN KEY (started_by_id) REFERENCES fg_users(id) ON DELETE SET NULL,
    INDEX idx_status     (status),
    INDEX idx_started_at (started_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- DONNÉES INITIALES : Catégories
-- ============================================================
INSERT IGNORE INTO fg_categories (`key`, name, description, severity, color_hex, icon, mauritanian_law_reference, facebook_policy_reference) VALUES
('fake_news',         'Fake News',          'Fausses informations délibérément diffusées',             'high',     '#EF4444', 'alert-triangle', 'Loi n° 2016-019 relative à la cybercriminalité - Art. 12 : Diffusion de fausses informations',     'Politique Facebook - Section Intégrité et authenticité'),
('hate_speech',       'Discours de Haine',  'Contenu incitant à la haine envers un groupe',            'critical', '#DC2626', 'shield-alert',   'Code pénal mauritanien - Art. 306 : Incitation à la haine raciale ou religieuse',                'Standards communautaires Facebook - Discours haineux'),
('cyberbullying',     'Cyberharcèlement',   'Harcèlement, intimidation ou menaces en ligne',           'high',     '#F97316', 'user-x',         'Loi n° 2016-019 - Art. 15 : Harcèlement électronique',                                         'Standards communautaires Facebook - Intimidation et harcèlement'),
('disinformation',    'Désinformation',     'Information trompeuse diffusée sans vérification',        'high',     '#F59E0B', 'info',           'Loi n° 2016-019 - Art. 13 : Propagation de fausses nouvelles',                                 'Politique Facebook - Informations erronées'),
('dangerous_content', 'Contenu Dangereux',  'Contenu pouvant causer un préjudice physique ou moral',   'critical', '#7C3AED', 'zap',            'Code pénal mauritanien - Art. 178 : Incitation à la violence',                                 'Standards communautaires Facebook - Violence et incitation'),
('safe',              'Contenu Sûr',        'Contenu ne présentant pas de risque détecté',             'low',      '#10B981', 'check-circle',   '', '');

-- ============================================================
-- Vérification finale
-- ============================================================
SELECT 'Tables créées avec succès !' AS Statut;
SHOW TABLES;
