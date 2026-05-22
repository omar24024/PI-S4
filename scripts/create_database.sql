-- ============================================================
-- FakeGuard - Script SQL avec noms de tables en Français
-- ============================================================

USE fakeguard_db;

-- ============================================================
-- 1. TABLE : Utilisateurs du système
-- Ancien nom : fg_users
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_utilisateurs (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    email        VARCHAR(100) NOT NULL UNIQUE,
    username     VARCHAR(50)  NOT NULL UNIQUE,
    password     VARCHAR(100) NOT NULL,
    role         ENUM('admin', 'analyst', 'viewer') DEFAULT 'analyst',
    is_active    TINYINT(1) DEFAULT 1,
    date_joined  DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 2. TABLE : Catégories de classification
-- Ancien nom : fg_categories (Reste identique)
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_categories (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    `key`       VARCHAR(30) NOT NULL UNIQUE,git remote -v
    name        VARCHAR(100) NOT NULL,
    severity    ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    color_hex   VARCHAR(7) DEFAULT '#3B82F6'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 3. TABLE : Contenus collectés (Posts)
-- Ancien nom : fg_collected_contents
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_contenus_collectes (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    platform      ENUM('facebook', 'tiktok', 'twitter', 'manual') DEFAULT 'facebook',
    text_content  LONGTEXT NOT NULL,
    account_name  VARCHAR(100) NOT NULL,
    collected_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_platform (platform)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 4. TABLE : Commentaires des posts
-- Ancien nom : fg_content_comments
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_commentaires (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    content_id  INT NOT NULL,
    author_name VARCHAR(100) NOT NULL,
    text        TEXT NOT NULL,
    FOREIGN KEY (content_id) REFERENCES fg_contenus_collectes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 5. TABLE : Résultats de l'analyse IA et validation
-- Ancien nom : fg_analysis_results
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_resultats_analyse (
    id                     INT AUTO_INCREMENT PRIMARY KEY,
    content_id             INT NOT NULL UNIQUE,
    predicted_category_id  INT NULL,
    confidence_score       FLOAT NOT NULL DEFAULT 0.0,
    justification_keywords JSON NULL,
    status                 ENUM('pending', 'processing', 'completed', 'failed') DEFAULT 'pending',
    analyzed_at            DATETIME DEFAULT CURRENT_TIMESTAMP,
    human_validation       ENUM('pending', 'confirmed', 'rejected') DEFAULT 'pending',
    validated_by_id        INT NULL,
    FOREIGN KEY (content_id)             REFERENCES fg_contenus_collectes(id) ON DELETE CASCADE,
    FOREIGN KEY (predicted_category_id) REFERENCES fg_categories(id) ON DELETE SET NULL,
    FOREIGN KEY (validated_by_id)        REFERENCES fg_utilisateurs(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 6. TABLE : Tâches de collecte Apify (Scraping Jobs)
-- Ancien nom : fg_collection_jobs
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_contenus_collectes (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    tache_id      INT NULL, -- NOUVEAU : Le lien vers la tâche de collecte
    platform      ENUM('facebook', 'tiktok', 'twitter', 'manual') DEFAULT 'facebook',
    text_content  LONGTEXT NOT NULL,
    account_name  VARCHAR(100) NOT NULL,
    collected_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_platform (platform),
    -- NOUVEAU : La relation mathématique (Foreign Key)
    FOREIGN KEY (tache_id) REFERENCES fg_taches_collecte(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 7. TABLE : Logs d'activité (Audit de sécurité)
-- Ancien nom : fg_activity_logs
-- ============================================================
CREATE TABLE IF NOT EXISTS fg_journaux_activite (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NULL,
    action     VARCHAR(50) NOT NULL,
    timestamp  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES fg_utilisateurs(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;