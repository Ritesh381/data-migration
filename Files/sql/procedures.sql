-- Safely adds a student. If email exists, does nothing (Idempotent).
CREATE OR REPLACE PROCEDURE register_student(
    p_name VARCHAR, 
    p_email VARCHAR,
    p_phone VARCHAR DEFAULT NULL
)
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO students (full_name, email, phone) 
    VALUES (p_name, p_email, p_phone)
    ON CONFLICT (email) DO NOTHING;
    -- log
    RAISE NOTICE 'Processed registration for %', p_email;
END;
$$;