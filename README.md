# Apple Health Data Parser

A Python CLI tool to filter and export Apple Health data from `export.xml` to JSON format.

## Features

- **Streaming XML parser** - Handles large files (1.5GB+) efficiently with low memory usage
- **Interactive type selection** - Displays all available data types, select by numbers or ranges
- **Date range filtering** - Filter data by start/end dates
- **All element types supported** - Records, Workouts, Activity Summaries, Audiograms with nested metadata

## Installation

```bash
cd health-data-parser
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Interactive Mode

Select data types interactively after scanning the file:

```bash
python -m src.main apple_health_export/export.xml output.json
```

### With Date Range Filter

Filter data within a specific date range:

```bash
python -m src.main apple_health_export/export.xml output.json \
  --start-date 2024-01-01 \
  --end-date 2024-12-31
```

### Export All Types

Skip interactive selection and export everything:

```bash
python -m src.main apple_health_export/export.xml output.json --all-types
```

### Verbose Logging

Enable detailed logging for debugging:

```bash
python -m src.main apple_health_export/export.xml output.json --verbose
```

## Type Selection Syntax

When prompted to enter type numbers, you can use:

- **Single number:** `1`
- **Multiple numbers:** `1,3,5,12`
- **Ranges:** `5-8` (includes 5,6,7,8)
- **Mixed:** `1,3,5-8,12-15,20`
- **All types:** `all`

## Output Format

The tool exports data as a JSON array with all attributes preserved:

```json
[
  {
    "type": "HKQuantityTypeIdentifierHeartRate",
    "sourceName": "Apple Watch",
    "startDate": "2025-05-12T18:01:30-06:00",
    "endDate": "2025-05-12T18:01:30-06:00",
    "value": "72",
    "unit": "count/min",
    "metadata": [
      {
        "key": "HKMetadataKeyHeartRateMotionContext",
        "value": "1"
      }
    ]
  },
  {
    "workoutActivityType": "HKWorkoutActivityTypeRunning",
    "sourceName": "Apple Watch",
    "startDate": "2017-12-10T09:38:18-06:00",
    "endDate": "2017-12-10T10:35:21-06:00",
    "duration": "56.45033351580302",
    "durationUnit": "min",
    "statistics": [
      {
        "type": "HKQuantityTypeIdentifierActiveEnergyBurned",
        "sum": "616.383",
        "unit": "Cal"
      }
    ]
  }
]
```

## Performance

For a 1.5GB export.xml file with 3.7M records:

- **Type discovery:** 30-60 seconds
- **Full parse (all types):** 2-5 minutes
- **Filtered parse:** 1-3 minutes
- **JSON export:** 10-30 seconds
- **Peak memory:** ~200-500 MB

## Project Structure

```
health-data-parser/
├── src/
│   ├── __init__.py
│   ├── main.py           # CLI entry point
│   ├── parser.py         # XML streaming parser
│   ├── models.py         # Data models
│   ├── filters.py        # Filtering logic
│   ├── discovery.py      # Type discovery scanner
│   ├── selector.py       # User selection interface
│   └── exporter.py       # JSON export
├── requirements.txt
└── README.md
```

## Supported Data Types

### Records
All HealthKit quantity and category types including:
- Heart Rate, HRV, Blood Pressure, Oxygen Saturation
- Steps, Distance, Flights Climbed, Exercise Time
- Body Mass, Height, Body Fat Percentage
- Sleep Analysis, Mindful Minutes
- Dietary Water, Nutrition
- Environmental Audio Exposure
- And 50+ more types

### Workouts
All workout activity types including:
- Running, Walking, Cycling, Swimming
- Strength Training, Yoga, Dance
- Sports (Basketball, Soccer, Tennis, etc.)
- And 20+ more activity types

### Activity Summaries
Daily activity ring data:
- Active Energy Burned
- Exercise Time
- Stand Hours

### Audiograms
Hearing test data with frequency sensitivity points

## How It Works

1. **Type Discovery:** Streams through the XML file to discover all unique data types
2. **Interactive Selection:** Displays types in a formatted table, user selects by numbers
3. **Streaming Parse:** Processes XML one element at a time to keep memory usage low
4. **Filtering:** Applies date range and type filters during parsing
5. **JSON Export:** Writes filtered data to JSON array with progress indication

## Error Handling

- **File not found:** Clear error message with file path
- **Invalid dates:** Validation with helpful error messages
- **Malformed XML:** Logs warnings but continues processing
- **Invalid selection:** Retry loop with clear feedback
- **Empty results:** Warning if no data matches filters

## Dependencies

- **lxml** - Fast XML parsing with streaming support
- **python-dateutil** - Robust date parsing
- **rich** - Beautiful CLI formatting and progress bars

## License

MIT

## Notes

- The tool parses `export.xml` fresh each time (no caching)
- Uses streaming to handle large files efficiently
- All dates are output in ISO 8601 format with timezone
- Nested metadata and statistics are preserved in output
- Progress bars show real-time parsing and export status
