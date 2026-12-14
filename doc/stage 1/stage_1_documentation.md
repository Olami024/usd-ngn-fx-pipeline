USD-NGN FX Data Engineering Pipeline
Stage 1: Core ETL Reliability
Technical Documentation: CBN API Extraction
Component: Data Extraction
File: src/extraction/cbn_extractor.py
Data Source: Central Bank of Nigeria (CBN) NFEM API
Development status: Initial implementation completed; reliability improvements and test coverage under development.

1. Introduction
Data extraction is the first stage of this  USD-NGN foreign exchange data pipeline project. Its responsibility is to retrieve exchange-rate information from the Central Bank of Nigeria (CBN) API and preserve the original response for subsequent processing.
The extraction component establishes the foundation for the ETL pipeline by retrieving source data without immediately modifying its original structure.
The implementation uses Python's Requests library to communicate with the CBN API and the JSON module to save the retrieved data locally.
2. Objective of the Extraction Component
The primary objectives are to:
Establish communication with the CBN NFEM API.
Retrieve official exchange-rate records.
Validate the HTTP response and basic response structure.
Preserve the original API response in JSON format.
Generate timestamped filenames for extraction records.
Record extraction activities and errors through logging.
Provide a file path that subsequent pipeline components can use.
3. Technologies and Python Libraries
Technology/library
Purpose
Python
Core programming language
Requests
HTTP communication with the CBN API
JSON
Serialisation and storage of API responses
Logging
Recording extraction activities and errors
Datetime
Generating UTC timestamps
Pathlib
Managing project directories and file paths

4. Extraction Architecture and Workflow
The extraction process follows these steps:
Step 1: Project directory identification
The Path module identifies the project root using the location of the executing Python file.
The raw data directory is defined as:
data/raw/
Step 2: Directory creation
The extractor checks for the existence of the raw data directory and creates it when necessary.
Step 3: API communication
The Requests library sends an HTTP GET request to the CBN NFEM API.
A timeout of 30 seconds is specified to prevent the request from waiting indefinitely.
Step 4: HTTP response validation
The raise_for_status() method checks whether the HTTP request was successful.
Unsuccessful HTTP responses raise an exception.
Step 5: JSON extraction
The API response is converted into Python data using the response.json() method.
Step 6: Response structure validation
The implementation checks that:
The response is a Python list.
The list contains at least one record.
Unexpected response structures and empty responses are rejected.
Step 7: Raw data preservation
The original API response is saved as a JSON file.
The filename includes a UTC timestamp in the following format:
cbn_rates_YYYYMMDDTHHMMSSZ.json
This allows separate extraction snapshots to be retained.
Step 8: Logging and exception handling
The logging module records:
Extraction initiation.
Successful extraction.
Number of retrieved records.
Output file location.
Extraction and response errors.
Exceptions are re-raised after logging so that failures are not silently ignored.
5. Error Handling
The current implementation addresses two broad categories of errors.
A. Request-related errors
The requests.RequestException handler captures request-related failures, including HTTP errors, connection problems and timeouts.
B. Response-related errors
The implementation raises a ValueError when:
The API response is not a list.
The API returns an empty list.
JSON decoding errors are also included in the response-related exception handling.
Important implementation note: json.JSONDecodeError inherits from ValueError, so explicitly listing both is redundant. Requests also has its own JSON decoding exception behaviour, which should be considered when refining exception handling.
6. Raw Data Preservation
An important architectural decision in this component is the preservation of raw API responses.
Instead of immediately transforming the exchange-rate records, the extractor stores the original response.
This provides several advantages:
Historical extraction snapshots.
Reprocessing when transformation logic changes.
Investigation of unexpected source data.
Improved data lineage and traceability.
Separation between extraction and transformation responsibilities.
The raw data is therefore the initial source layer for subsequent ETL operations.
7. Testing Considerations
The extraction component requires testing to establish that it behaves correctly under normal and exceptional conditions.
The following scenarios form the extraction testing checklist:
Test scenario
Expected behaviour
Successful HTTP 200 response
Retrieve and save valid records
HTTP 500 response
Raise a request-related exception
Request timeout
Raise a timeout-related exception
Empty API response
Raise a validation error
Dictionary returned instead of a list
Reject the unexpected structure
Invalid JSON response
Raise an appropriate decoding error
Malformed records inside a list
Requires additional record-level validation
Raw data directory cannot be written to
Surface the filesystem error

Automated tests should mock external API requests to avoid depending on the availability of the live CBN API.
Useful testing tools include:
Pytest for test execution.
unittest.mock for simulating API behaviour.
tmp_path for temporary file storage.
monkeypatch for replacing dependencies and configuration.
caplog for inspecting logging output.
pytest.raises for testing expected exceptions.
8. Current Limitations and Proposed Improvements
Although the initial extractor implements basic request handling and response validation, further reliability improvements can be considered.
Area
Current position
Proposed improvement
API endpoint
Defined as a constant
Consider configurable endpoints
HTTP request
Uses a 30-second timeout
Evaluate retry policies
Response validation
Validates list structure
Introduce record-level validation
File storage
Direct JSON writing
Consider atomic file writing
Filename generation
UTC timestamp to seconds
Prevent possible filename collisions
Logging
Configured within the module
Consider centralised logging
Data provenance
Source API and raw file
Record additional extraction metadata

These improvements should be implemented and tested incrementally rather than introduced without a clear requirement.
9. Engineering Concepts Learned
This development stage reinforces several important data engineering principles.
Separation of concerns: Extraction, transformation and loading should have distinct responsibilities.
Raw data preservation: Original source data should be retained before transformation to support traceability and reprocessing.
Defensive programming: External API responses should not be assumed to be valid simply because a request succeeds.
Exception handling: Errors should be recorded and propagated appropriately rather than silently ignored.
Testability: External dependencies should be isolated during automated testing.
Data provenance: Extraction timestamps, source information and historical snapshots contribute to data traceability.
10. Stage 1 Development Status
Stage: Stage 1 – Core ETL Reliability
Status: Completed
Automated test results: 24 tests passed.
The initial implementation of the USD-NGN FX data pipeline has successfully established the core ETL workflow.
The pipeline currently consists of three major components:
Extraction: Retrieves official exchange-rate records from the CBN NFEM API and preserves the original response in JSON format.
Transformation: Processes the extracted records into a structured format suitable for storage and analysis.
Loading: Loads processed exchange-rate records into PostgreSQL.
10.1 Database Implementation
PostgreSQL serves as the relational database for the pipeline.
The fx_rates table provides a central structure for storing exchange-rate observations, including:
Data source.
Market type.
Base and quote currencies.
Rate type.
Exchange rate.
Observation date.
Source record identifier.
Source URL.
Ingestion timestamp.
Database constraints enforce valid market types, currencies, positive exchange rates and appropriate rate types.
A unique constraint named uq_fx_rates_observation prevents duplicate observations based on source, market type, currency pair, rate type and observation date.
10.2 Automated Testing Results
The project currently has 24 passing automated tests.
Component
Tests
Result
Extraction
Included in existing suite
Passed
Transformation
Included in existing suite
Passed
Loading
7
Passed
Complete test suite
24
Passed


The loading tests cover:
Successful record loading.
Duplicate record handling.
Missing processed files.
Empty CSV files.
Missing required columns.
Invalid observation dates.
Database insertion failures.

The extraction and transformation tests use mocked dependencies and temporary files where appropriate. The loading tests use a mocked SQLAlchemy engine to avoid modifying the actual database during unit testing.
10.3 Manual Database Verification
The loading component was also executed against the local PostgreSQL database.
Database records were subsequently inspected to verify that the processed exchange-rate observations had been stored.
This provided an additional practical check beyond the automated unit tests.
10.4 Stage 1 Completion Assessment
The following capabilities have been established:
CBN API communication and data extraction.
Raw JSON data preservation.
Basic response validation.
Data transformation and processing.
PostgreSQL database connectivity.
Relational table design and constraints.
Duplicate prevention through database uniqueness.
Processed CSV loading.
Logging and exception handling.
Automated extraction, transformation and loading tests.
Manual verification of PostgreSQL records.
10.5 Known Limitations and Future Improvements
Although the core ETL workflow is operational, further engineering improvements remain relevant:
Automated database integration testing.
Automated end-to-end ETL testing.
Stronger record-level data validation.
More comprehensive data quality checks.
Improved retry and recovery mechanisms.
Centralised logging.
Atomic file writing.
Additional data sources, including parallel-market exchange rates.

These improvements will be addressed progressively in subsequent development activities.
11. Conclusion
Stage 1 established the foundational ETL architecture of the USD-NGN FX Data Engineering Pipeline.
The project now retrieves official exchange-rate data from the CBN NFEM API, transforms the records into a structured format and loads them into a PostgreSQL database.
The implementation is supported by 24 passing automated tests and successful manual database verification.
This milestone provides a reliable foundation for the next development stage: expanding data sources and strengthening the pipeline's data infrastructure.
Stage 1: Core ETL Reliability – Completed.
