// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title SupplyChainSensorLogger
 * @dev Blockchain-based immutable logging for IoT sensor readings
 * Designed for medical supply chain and cold chain monitoring
 */
contract SupplyChainSensorLogger {
    
    struct SensorReading {
        uint256 id;
        int256 temperature;      // in Celsius * 10 (e.g., 25 = 2.5°C)
        int256 humidity;         // in percentage * 10
        uint256 lightStatus;     // 0 = off, 1 = on
        uint256 vibration;       // shock/vibration level
        string timestamp;        // ISO format timestamp
        string dataHash;         // SHA-256 hash of reading
        address sensorDevice;    // Device address
        uint256 blockNumber;     // Block number when recorded
        uint256 blockTimestamp;  // Block timestamp
    }
    
    // Storage
    mapping(uint256 => SensorReading) public readings;
    uint256 public readingCount;
    
    // Events
    event ReadingRecorded(
        uint256 indexed id,
        int256 temperature,
        int256 humidity,
        uint256 lightStatus,
        uint256 vibration,
        string timestamp,
        string dataHash,
        address indexed sensorDevice,
        uint256 blockNumber
    );
    
    event AlertTriggered(
        uint256 indexed readingId,
        string alertType,
        string message
    );
    
    /**
     * @dev Record a new sensor reading
     */
    function recordReading(
        int256 _temp,
        int256 _hum,
        uint256 _light,
        uint256 _shock,
        string memory _timestamp,
        string memory _hash
    ) public returns (uint256) {
        readingCount++;
        
        readings[readingCount] = SensorReading({
            id: readingCount,
            temperature: _temp,
            humidity: _hum,
            lightStatus: _light,
            vibration: _shock,
            timestamp: _timestamp,
            dataHash: _hash,
            sensorDevice: msg.sender,
            blockNumber: block.number,
            blockTimestamp: block.timestamp
        });
        
        emit ReadingRecorded(
            readingCount,
            _temp,
            _hum,
            _light,
            _shock,
            _timestamp,
            _hash,
            msg.sender,
            block.number
        );
        
        // Check thresholds and emit alerts
        checkThresholds(readingCount, _temp, _hum);
        
        return readingCount;
    }
    
    /**
     * @dev Check if reading violates safety thresholds
     */
    function checkThresholds(uint256 _id, int256 _temp, int256 _hum) private {
        // Medical storage: 2-8°C (20-80 in our scale)
        if (_temp < 20 || _temp > 80) {
            emit AlertTriggered(
                _id,
                "TEMPERATURE_VIOLATION",
                "Temperature outside safe range (2-8 C)"
            );
        }
        
        // Humidity: 30-60%
        if (_hum < 300 || _hum > 600) {
            emit AlertTriggered(
                _id,
                "HUMIDITY_VIOLATION",
                "Humidity outside safe range (30-60%)"
            );
        }
    }
    
    /**
     * @dev Retrieve a specific reading
     */
    function getReading(uint256 _id) public view returns (
        uint256 id,
        int256 temperature,
        int256 humidity,
        uint256 lightStatus,
        uint256 vibration,
        string memory timestamp,
        string memory dataHash,
        address sensorDevice,
        uint256 blockNumber,
        uint256 blockTimestamp
    ) {
        require(_id > 0 && _id <= readingCount, "Invalid reading ID");
        SensorReading memory reading = readings[_id];
        return (
            reading.id,
            reading.temperature,
            reading.humidity,
            reading.lightStatus,
            reading.vibration,
            reading.timestamp,
            reading.dataHash,
            reading.sensorDevice,
            reading.blockNumber,
            reading.blockTimestamp
        );
    }
    
    /**
     * @dev Get latest N readings
     */
    function getLatestReadings(uint256 _count) public view returns (uint256[] memory) {
        uint256 count = _count;
        if (count > readingCount) {
            count = readingCount;
        }
        
        uint256[] memory latestIds = new uint256[](count);
        for (uint256 i = 0; i < count; i++) {
            latestIds[i] = readingCount - i;
        }
        
        return latestIds;
    }
    
    /**
     * @dev Get total reading count
     */
    function getTotalReadings() public view returns (uint256) {
        return readingCount;
    }
    
    /**
     * @dev Verify data integrity
     */
    function verifyReading(uint256 _id, string memory _hash) public view returns (bool) {
        require(_id > 0 && _id <= readingCount, "Invalid reading ID");
        return keccak256(bytes(readings[_id].dataHash)) == keccak256(bytes(_hash));
    }
}

