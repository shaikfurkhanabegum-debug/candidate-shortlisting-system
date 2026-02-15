-- ============================================
-- Candidate Shortlisting System Database
-- ============================================

-- =========================
-- 1️⃣ CANDIDATES TABLE
-- =========================

CREATE TABLE IF NOT EXISTS candidates (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password TEXT NOT NULL,
    skills TEXT NOT NULL,
    experience INTEGER NOT NULL,
    status VARCHAR(20) DEFAULT 'Pending'
);

-- =========================
-- 2️⃣ JOBS TABLE
-- =========================

CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    required_skills TEXT NOT NULL,
    min_experience INTEGER NOT NULL
);

-- =========================
-- 3️⃣ OPTIONAL: INSERT SAMPLE JOBS
-- (Helpful for testing)
-- =========================

INSERT INTO jobs (title, required_skills, min_experience)
VALUES 
('Python Developer', 'Python, Flask, SQL', 2),
('Frontend Developer', 'HTML, CSS, JavaScript', 1)
ON CONFLICT DO NOTHING;
