-- ============================================
-- NASA Exoplanet Discovery Database Schema
-- PostgreSQL Version
-- ============================================
-- This schema creates a normalized relational database
-- for storing exoplanet discovery data from NASA
-- ============================================

-- Create database (run this separately if needed)
-- CREATE DATABASE exoplanet_db;

-- Drop tables if they exist (for testing/recreation)
-- CASCADE ensures dependent objects are also dropped
DROP TABLE IF EXISTS planet_discoveries CASCADE;
DROP TABLE IF EXISTS planet_measurements CASCADE;
DROP TABLE IF EXISTS planets CASCADE;
DROP TABLE IF EXISTS stars CASCADE;
DROP TABLE IF EXISTS discovery_methods CASCADE;
DROP TABLE IF EXISTS facilities CASCADE;
DROP TABLE IF EXISTS telescopes CASCADE;
DROP TABLE IF EXISTS instruments CASCADE;

-- ============================================
-- 1. STARS TABLE
-- ============================================
-- Stores information about host stars
CREATE TABLE stars (
    star_id SERIAL PRIMARY KEY,
    hostname TEXT NOT NULL UNIQUE,
    hd_name TEXT,
    hip_name TEXT,
    tic_id TEXT,
    gaia_dr2_id TEXT,
    gaia_dr3_id TEXT,
    sy_snum INTEGER,  -- Number of stars in system
    sy_pnum INTEGER,  -- Number of planets
    sy_mnum INTEGER,  -- Number of moons
    cb_flag INTEGER,  -- Circumbinary flag
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_stars_hostname ON stars(hostname);
CREATE INDEX idx_stars_hd_name ON stars(hd_name);
CREATE INDEX idx_stars_hip_name ON stars(hip_name);

-- ============================================
-- 2. DISCOVERY METHODS TABLE
-- ============================================
-- Lookup table for discovery methods
CREATE TABLE discovery_methods (
    method_id SERIAL PRIMARY KEY,
    method_name TEXT NOT NULL UNIQUE
);

-- Insert common discovery methods
INSERT INTO discovery_methods (method_name) VALUES
    ('Radial Velocity'),
    ('Transit'),
    ('Microlensing'),
    ('Imaging'),
    ('Astrometry'),
    ('Orbital Brightness Modulation'),
    ('Eclipse Timing Variations'),
    ('Pulsar Timing'),
    ('Disk Kinematics');

-- ============================================
-- 3. FACILITIES TABLE
-- ============================================
-- Stores discovery facilities
CREATE TABLE facilities (
    facility_id SERIAL PRIMARY KEY,
    facility_name TEXT NOT NULL UNIQUE,
    locale TEXT  -- Ground/Space
);

CREATE INDEX idx_facilities_name ON facilities(facility_name);

-- ============================================
-- 4. TELESCOPES TABLE
-- ============================================
-- Stores telescope information
CREATE TABLE telescopes (
    telescope_id SERIAL PRIMARY KEY,
    telescope_name TEXT NOT NULL UNIQUE,
    facility_id INTEGER,
    FOREIGN KEY (facility_id) REFERENCES facilities(facility_id)
);

CREATE INDEX idx_telescopes_name ON telescopes(telescope_name);
CREATE INDEX idx_telescopes_facility ON telescopes(facility_id);

-- ============================================
-- 5. INSTRUMENTS TABLE
-- ============================================
-- Stores instrument information
CREATE TABLE instruments (
    instrument_id SERIAL PRIMARY KEY,
    instrument_name TEXT NOT NULL UNIQUE,
    telescope_id INTEGER,
    FOREIGN KEY (telescope_id) REFERENCES telescopes(telescope_id)
);

CREATE INDEX idx_instruments_name ON instruments(instrument_name);

-- ============================================
-- 6. PLANETS TABLE
-- ============================================
-- Main table for planet information
CREATE TABLE planets (
    planet_id SERIAL PRIMARY KEY,
    pl_name TEXT NOT NULL UNIQUE,
    pl_letter TEXT,
    star_id INTEGER NOT NULL,
    default_flag INTEGER DEFAULT 0,
    soltype TEXT,  -- Solution type (e.g., "Published Confirmed")
    pl_controv_flag INTEGER DEFAULT 0,  -- Controversial flag
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (star_id) REFERENCES stars(star_id)
);

CREATE INDEX idx_planets_name ON planets(pl_name);
CREATE INDEX idx_planets_star ON planets(star_id);
CREATE INDEX idx_planets_default ON planets(default_flag);

-- ============================================
-- 7. PLANET DISCOVERIES TABLE
-- ============================================
-- Stores discovery information for each planet
CREATE TABLE planet_discoveries (
    discovery_id SERIAL PRIMARY KEY,
    planet_id INTEGER NOT NULL,
    method_id INTEGER,
    disc_year INTEGER,
    disc_refname TEXT,
    disc_pubdate TEXT,
    disc_locale TEXT,
    facility_id INTEGER,
    telescope_id INTEGER,
    instrument_id INTEGER,
    -- Detection flags
    rv_flag INTEGER DEFAULT 0,
    pul_flag INTEGER DEFAULT 0,
    ptv_flag INTEGER DEFAULT 0,
    tran_flag INTEGER DEFAULT 0,
    ast_flag INTEGER DEFAULT 0,
    obm_flag INTEGER DEFAULT 0,
    micro_flag INTEGER DEFAULT 0,
    etv_flag INTEGER DEFAULT 0,
    ima_flag INTEGER DEFAULT 0,
    dkin_flag INTEGER DEFAULT 0,
    FOREIGN KEY (planet_id) REFERENCES planets(planet_id),
    FOREIGN KEY (method_id) REFERENCES discovery_methods(method_id),
    FOREIGN KEY (facility_id) REFERENCES facilities(facility_id),
    FOREIGN KEY (telescope_id) REFERENCES telescopes(telescope_id),
    FOREIGN KEY (instrument_id) REFERENCES instruments(instrument_id)
);

CREATE INDEX idx_discoveries_planet ON planet_discoveries(planet_id);
CREATE INDEX idx_discoveries_method ON planet_discoveries(method_id);
CREATE INDEX idx_discoveries_year ON planet_discoveries(disc_year);
CREATE INDEX idx_discoveries_facility ON planet_discoveries(facility_id);

-- ============================================
-- 8. PLANET MEASUREMENTS TABLE
-- ============================================
-- Stores physical measurements of planets
CREATE TABLE planet_measurements (
    measurement_id SERIAL PRIMARY KEY,
    planet_id INTEGER NOT NULL,
    -- Orbital parameters
    pl_orbper DOUBLE PRECISION,  -- Orbital period [days]
    pl_orbpererr1 DOUBLE PRECISION,
    pl_orbpererr2 DOUBLE PRECISION,
    pl_orbsmax DOUBLE PRECISION,  -- Semi-major axis [au]
    pl_orbsmaxerr1 DOUBLE PRECISION,
    pl_orbsmaxerr2 DOUBLE PRECISION,
    pl_orbeccen DOUBLE PRECISION,  -- Eccentricity
    pl_orbeccenerr1 DOUBLE PRECISION,
    pl_orbeccenerr2 DOUBLE PRECISION,
    -- Physical properties
    pl_rade DOUBLE PRECISION,  -- Radius [Earth radii]
    pl_radeerr1 DOUBLE PRECISION,
    pl_radeerr2 DOUBLE PRECISION,
    pl_radj DOUBLE PRECISION,  -- Radius [Jupiter radii]
    pl_radjerr1 DOUBLE PRECISION,
    pl_radjerr2 DOUBLE PRECISION,
    pl_masse DOUBLE PRECISION,  -- Mass [Earth masses]
    pl_masseerr1 DOUBLE PRECISION,
    pl_masseerr2 DOUBLE PRECISION,
    pl_massj DOUBLE PRECISION,  -- Mass [Jupiter masses]
    pl_massjerr1 DOUBLE PRECISION,
    pl_massjerr2 DOUBLE PRECISION,
    pl_dens DOUBLE PRECISION,  -- Density [g/cm^3]
    pl_denserr1 DOUBLE PRECISION,
    pl_denserr2 DOUBLE PRECISION,
    -- Environmental properties
    pl_insol DOUBLE PRECISION,  -- Insolation flux [Earth flux]
    pl_insolerr1 DOUBLE PRECISION,
    pl_insolerr2 DOUBLE PRECISION,
    pl_eqt DOUBLE PRECISION,  -- Equilibrium temperature [K]
    pl_eqterr1 DOUBLE PRECISION,
    pl_eqterr2 DOUBLE PRECISION,
    -- Additional parameters
    pl_refname TEXT,  -- Reference for measurements
    FOREIGN KEY (planet_id) REFERENCES planets(planet_id)
);

CREATE INDEX idx_measurements_planet ON planet_measurements(planet_id);
CREATE INDEX idx_measurements_radius ON planet_measurements(pl_rade);
CREATE INDEX idx_measurements_mass ON planet_measurements(pl_masse);
CREATE INDEX idx_measurements_temp ON planet_measurements(pl_eqt);

-- ============================================
-- END OF SCHEMA
-- ============================================

