
DROP TABLE IF EXISTS fact_predictions CASCADE;
DROP TABLE IF EXISTS dim_country CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS raw_happiness_events CASCADE;


CREATE TABLE raw_happiness_events (
    id SERIAL PRIMARY KEY,
    country VARCHAR(100),
    year INT,
    gdp NUMERIC,
    family_score NUMERIC,
    health NUMERIC,
    freedom NUMERIC,
    generosity NUMERIC,
    corruption NUMERIC,
    actual_happiness_score NUMERIC,
    processing_status VARCHAR(50) NOT NULL 
);



CREATE TABLE dim_country (
    country_id SERIAL PRIMARY KEY,
    country_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE dim_date (
    date_id INT PRIMARY KEY, 
    year INT UNIQUE NOT NULL
);

CREATE TABLE fact_predictions (
    prediction_id SERIAL PRIMARY KEY,
    raw_event_id INT NOT NULL,           
    country_id INT,                      
    date_id INT,                        
    country VARCHAR(100) NOT NULL,       
    year INT NOT NULL,
    predicted_score NUMERIC NOT NULL,    
    actual_score NUMERIC NOT NULL,       
    prediction_error NUMERIC NOT NULL,   
    prediction_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Restricciones de Integridad Referencial
    CONSTRAINT fk_fact_raw_event FOREIGN KEY (raw_event_id) REFERENCES raw_happiness_events(id) ON DELETE CASCADE,
    CONSTRAINT fk_fact_country FOREIGN KEY (country_id) REFERENCES dim_country(country_id),
    CONSTRAINT fk_fact_date FOREIGN KEY (date_id) REFERENCES dim_date(date_id)
);


INSERT INTO dim_date (date_id, year) VALUES 
(2015, 2015), (2016, 2016), (2017, 2017), (2018, 2018), (2019, 2019)
ON CONFLICT DO NOTHING;