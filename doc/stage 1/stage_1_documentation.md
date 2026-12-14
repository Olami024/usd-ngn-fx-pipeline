USD-NGN FX Data Engineering Pipeline

Stage 1: Core ETL Reliability

Technical Documentation: CBN API Extraction

Document detail	Description
Component	Data extraction
Source file	src/extraction/cbn_extractor.py
Data source	Central Bank of Nigeria (CBN) NFEM API
Stage status	Completed
Test suite status	24 automated tests passed across extraction, transformation and loading


Document scope: This document explains the CBN extraction component and records the overall completion status of Stage 1. The 24 passing tests cover the pipeline's extraction, transformation and loading components; they should not be interpreted as 24 extraction-only tests.

1. Introduction
Data extraction is the first stage of the USD-NGN foreign exchange data pipeline. Its responsibility is to retrieve exchange-rate information from the Central Bank of Nigeria (CBN) API and preserve the original response for subsequent processing.

The extraction component establishes the foundation for the ETL pipeline by retrieving source data without immediately modifying its original structure.

The implementation uses Python's requests library to communicate with the CBN API and Python's JSON functionality to save the retrieved data locally.

2. Objectives of the Extraction Component
The extraction component is designed to:
- Establish communication with the CBN NFEM API.
- Retrieve official exchange-rate records.
- Validate the HTTP response and basic response structure.
- Preserve the original API response in JSON format.
- Generate timestamped filenames for extraction records.
- Record extraction activities and errors through logging.
- Return a file path that subsequent pipeline components can use.
  
3. Technologies and Python Libraries
Technology or library	Purpose
Python	Core programming language
Requests	HTTP communication with the CBN API
JSON	Serialisation and storage of API responses
Logging	Recording extraction activities and errors
Datetime	Generating UTC timestamps
Pathlib	Managing project directories and file paths


4. Extraction Architecture and Workflow
The extraction process follows the workflow below.
Step 1: Identify the project directory
The pathlib module identifies the project root using the location of the executing Python file.

The raw data directory is:
data/raw/
Step 2: Create the output directory
The extractor checks whether the raw data directory exists and creates it when necessary.
Step 3: Communicate with the API
The Requests library sends an HTTP GET request to the CBN NFEM API.

A timeout of 30 seconds is specified to prevent the request from waiting indefinitely.
Step 4: Validate the HTTP response
The raise_for_status() method checks whether the HTTP request was successful. Unsuccessful HTTP responses raise an exception.
Step 5: Extract the JSON response
The API response is converted into Python data using the response.json() method.
Step 6: Validate the response structure
The implementation checks that:
- The response is a Python list.
- The list contains at least one record.
Unexpected response structures and empty responses are rejected.
Step 7: Preserve the raw data
The original API response is saved as a JSON file. The filename includes a UTC timestamp in this format:
cbn_rates_YYYYMMDDTHHMMSSZ.json
Timestamped filenames allow separate extraction snapshots to be retained.
Step 8: Log activity and handle exceptions
The logging module records:
- Extraction initiation.
- Successful extraction.
- Number of retrieved records.
- Output file location.
- Extraction and response errors.
Exceptions are re-raised after logging so that failures are not silently ignored.

5. Error Handling
The current implementation addresses two broad categories of errors.
5.1 Request-related errors
The requests.RequestException handler captures request-related failures, including HTTP errors, connection problems and timeouts.

5.2 Response-related errors
The implementation raises a ValueError when:
- The API response is not a list.
- The API returns an empty list.
JSON decoding errors are also handled as response-related failures.

Implementation note: Python's json.JSONDecodeError inherits from ValueError, so explicitly listing both exception types may be redundant in an exception handler. Requests also has its own JSON-decoding exception behaviour, which should be considered when refining exception handling.

6. Raw Data Preservation
An important architectural decision in this component is the preservation of raw API responses.

Instead of immediately transforming the exchange-rate records, the extractor stores the original response. This provides several advantages:
- Retention of historical extraction snapshots.
- Reprocessing when transformation logic changes.
- Investigation of unexpected source data.
- Improved data lineage and traceability.
- Separation between extraction and transformation responsibilities.
The raw data therefore serves as the initial source layer for subsequent ETL operations.

7. Testing Considerations
The extraction component should be tested under normal and exceptional conditions. The following scenarios describe relevant verification cases.
Test scenario	Expected behaviour
Successful HTTP 200 response	Retrieve and save valid records
HTTP 500 response	Raise a request-related exception
Request timeout	Raise a timeout-related exception
Empty API response	Raise a validation error
Dictionary returned instead of a list	Reject the unexpected structure
Invalid JSON response	Raise an appropriate decoding error
Malformed records inside a list	Require additional record-level validation
Raw data directory cannot be written to	Surface the filesystem error


Automated tests should mock external API requests to avoid depending on the availability of the live CBN API.

Useful testing tools include:
Tool or feature	Purpose
pytest	Test execution
unittest.mock	Simulating API behaviour and isolating dependencies
tmp_path	Providing temporary file storage
monkeypatch	Replacing dependencies and configuration during tests
caplog	Inspecting logging output
pytest.raises	Checking that expected exceptions are raised


The scenarios above are testing considerations; they should not all be treated as completed tests unless they have been implemented and executed.

8. Current Limitations and Proposed Improvements
The extractor implements request handling and basic response validation. Further reliability improvements can be considered.
Area	Current position	Proposed improvement
API endpoint	Defined as a constant	Consider configurable endpoints
HTTP request	Uses a 30-second timeout	Evaluate retry policies
Response validation	Validates list structure	Introduce record-level validation
File storage	Uses direct JSON writing	Consider atomic file writing
Filename generation	Uses a UTC timestamp to seconds	Prevent possible filename collisions
Logging	Configured within the module	Consider centralised logging
Data provenance	Records the source API and raw file	Record additional extraction metadata


These improvements should be implemented and tested incrementally rather than introduced without a clear requirement.

9. Engineering Concepts Demonstrated
This component reinforces several important data engineering principles.
- Separation of concerns: Extraction, transformation and loading should have distinct responsibilities.
- Raw data preservation: Original source data should be retained before transformation to support traceability and reprocessing.
- Defensive programming: External API responses should not be assumed to be valid simply because a request succeeds.
- Exception handling: Errors should be recorded and propagated appropriately rather than silently ignored.
- Testability: External dependencies should be isolated during automated testing.
- Data provenance: Extraction timestamps, source information and historical snapshots contribute to data traceability.
- 
10. Stage 1: Core ETL Reliability — Completion Record
Item	Status
Development stage	Stage 1: Core ETL Reliability
Overall status	Completed
Automated test suite	24 tests passed
Database verification	Records manually inspected in PostgreSQL


The initial implementation of the USD-NGN FX data pipeline established the core ETL workflow. The pipeline consists of three major components:
1. Extraction: Retrieves official exchange-rate records from the CBN NFEM API and preserves the original response in JSON format.
2. Transformation: Processes the extracted records into a structured format suitable for storage and analysis.
3. Loading: Loads processed exchange-rate records into PostgreSQL.
   
10.1 Database Implementation
PostgreSQL serves as the relational database for the pipeline.

The fx_rates table stores exchange-rate observations with the following fields:
Field	Description
source	Data source
market_type	Market classification
base_currency	Base currency
quote_currency	Quote currency
rate_type	Type of exchange-rate observation
rate	Exchange rate
observation_date	Date of the observation
source_record_id	Source record identifier
source_url	Source URL
ingested_at	Ingestion timestamp


Database constraints enforce valid market types, currency formats, positive exchange rates and appropriate rate types.

A unique constraint named uq_fx_rates_observation prevents duplicate observations based on source, market type, currency pair, rate type and observation date.

10.2 Automated Testing Results
The project has 24 passing automated tests across the extraction, transformation and loading components.
Component	Test count information	Result
Extraction	Included in the existing test suite	Passed
Transformation	Included in the existing test suite	Passed
Loading	7	Passed
Complete test suite	24	Passed


The seven loading tests cover:
1. Successful record loading.
2. Duplicate record handling.
3. Missing processed files.
4. Empty CSV files.
5. Missing required columns.
6. Invalid observation dates.
7. Database insertion failures.
The extraction and transformation tests use mocked dependencies and temporary files where appropriate. The loading tests use a mocked SQLAlchemy engine to avoid modifying the actual database during unit testing.
10.3 Manual Database Verification
The loading component was also executed against the local PostgreSQL database. Database records were subsequently inspected to verify that the processed exchange-rate observations had been stored.

This provided an additional practical check beyond the automated unit tests.
10.4 Stage 1 Completion Assessment
The following capabilities have been established:
- CBN API communication and data extraction.
- Raw JSON data preservation.
- Basic response validation.
- Data transformation and processing.
- PostgreSQL database connectivity.
- Relational table design and constraints.
- Duplicate prevention through database uniqueness.
- Processed CSV loading.
- Logging and exception handling.
- Automated extraction, transformation and loading tests.
- Manual verification of PostgreSQL records.
10.5 Known Limitations and Future Improvements
Although the core ETL workflow is operational, further engineering improvements remain relevant:
- Automated database integration testing.
- Automated end-to-end ETL testing.
- Stronger record-level data validation.
- More comprehensive data quality checks.
- Improved retry and recovery mechanisms.
- Centralised logging.
- Atomic file writing.
- Additional data sources, including parallel-market exchange rates.
These improvements will be addressed progressively in subsequent development stages.

11. Conclusion
Stage 1 established the foundational ETL architecture of the USD-NGN FX Data Engineering Pipeline.

The project now retrieves official exchange-rate data from the CBN NFEM API, transforms the records into a structured format and loads them into a PostgreSQL database.

The implementation is supported by 24 passing automated tests and successful manual database verification. This milestone provides a foundation for the next development stage: expanding data sources and strengthening the pipeline's data infrastructure.

Stage 1: Core ETL Reliability — Completed.