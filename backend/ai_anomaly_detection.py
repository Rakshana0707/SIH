import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import json
import math

class TouristAnomalyDetector:
    def __init__(self):
        self.normal_patterns = {}
        self.risk_zones = [
            {"name": "Border Area", "lat": 25.5, "lng": 91.5, "radius": 5000, "risk": "high"},
            {"name": "Dense Forest", "lat": 25.3, "lng": 91.3, "radius": 3000, "risk": "medium"},
            {"name": "Mountain Pass", "lat": 25.7, "lng": 91.7, "radius": 2000, "risk": "high"}
        ]
        
    def calculate_distance(self, lat1, lng1, lat2, lng2):
        """Calculate distance between two coordinates in meters"""
        R = 6371000  # Earth's radius in meters
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lng = math.radians(lng2 - lng1)
        
        a = (math.sin(delta_lat/2) * math.sin(delta_lat/2) + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * 
             math.sin(delta_lng/2) * math.sin(delta_lng/2))
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c

    def detect_location_dropout(self, tourist_id, location_history):
        """Detect sudden location signal loss"""
        if len(location_history) < 2:
            return {"anomaly": False}
            
        last_update = datetime.fromisoformat(location_history[-1]["timestamp"])
        time_since_last = datetime.now() - last_update
        
        if time_since_last > timedelta(hours=2):
            return {
                "anomaly": True,
                "type": "LOCATION_DROPOUT",
                "severity": "HIGH",
                "message": f"No location update for {time_since_last.total_seconds()/3600:.1f} hours",
                "last_known_location": location_history[-1]
            }
        
        return {"anomaly": False}

    def detect_prolonged_inactivity(self, tourist_id, location_history):
        """Detect if tourist hasn't moved for extended period"""
        if len(location_history) < 5:
            return {"anomaly": False}
            
        recent_locations = location_history[-5:]
        distances = []
        
        for i in range(1, len(recent_locations)):
            dist = self.calculate_distance(
                recent_locations[i-1]["lat"], recent_locations[i-1]["lng"],
                recent_locations[i]["lat"], recent_locations[i]["lng"]
            )
            distances.append(dist)
        
        avg_movement = sum(distances) / len(distances)
        time_span = (datetime.fromisoformat(recent_locations[-1]["timestamp"]) - 
                    datetime.fromisoformat(recent_locations[0]["timestamp"]))
        
        if avg_movement < 50 and time_span > timedelta(hours=4):  # Less than 50m movement in 4+ hours
            return {
                "anomaly": True,
                "type": "PROLONGED_INACTIVITY",
                "severity": "MEDIUM",
                "message": f"Minimal movement ({avg_movement:.1f}m) over {time_span.total_seconds()/3600:.1f} hours",
                "location": recent_locations[-1]
            }
        
        return {"anomaly": False}

    def detect_route_deviation(self, tourist_id, planned_route, current_location):
        """Detect significant deviation from planned itinerary"""
        if not planned_route:
            return {"anomaly": False}
        
        # Simple route deviation check - distance from nearest planned point
        min_distance = float('inf')
        nearest_point = None
        
        for point in planned_route:
            distance = self.calculate_distance(
                current_location["lat"], current_location["lng"],
                point["lat"], point["lng"]
            )
            if distance < min_distance:
                min_distance = distance
                nearest_point = point
        
        if min_distance > 10000:  # More than 10km from planned route
            return {
                "anomaly": True,
                "type": "ROUTE_DEVIATION",
                "severity": "MEDIUM",
                "message": f"Tourist is {min_distance/1000:.1f}km from planned route",
                "current_location": current_location,
                "nearest_planned_point": nearest_point
            }
        
        return {"anomaly": False}

    def detect_high_risk_zone_entry(self, current_location):
        """Detect entry into high-risk zones"""
        alerts = []
        
        for zone in self.risk_zones:
            distance = self.calculate_distance(
                current_location["lat"], current_location["lng"],
                zone["lat"], zone["lng"]
            )
            
            if distance <= zone["radius"]:
                severity = "HIGH" if zone["risk"] == "high" else "MEDIUM"
                alerts.append({
                    "anomaly": True,
                    "type": "HIGH_RISK_ZONE_ENTRY",
                    "severity": severity,
                    "message": f"Tourist entered {zone['risk']} risk zone: {zone['name']}",
                    "zone": zone,
                    "distance_from_center": distance
                })
        
        return alerts if alerts else [{"anomaly": False}]

    def detect_panic_pattern(self, tourist_id, recent_activities):
        """Detect patterns indicating distress"""
        panic_indicators = 0
        
        for activity in recent_activities:
            # Check for rapid location changes
            if activity.get("type") == "location" and activity.get("speed", 0) > 100:  # >100 km/h
                panic_indicators += 1
            
            # Check for repeated help requests
            if activity.get("type") == "help_request":
                panic_indicators += 2
            
            # Check for off-hours activity in risky areas
            activity_time = datetime.fromisoformat(activity["timestamp"])
            if activity_time.hour < 6 or activity_time.hour > 22:  # Night time activity
                panic_indicators += 1
        
        if panic_indicators >= 3:
            return {
                "anomaly": True,
                "type": "PANIC_PATTERN",
                "severity": "HIGH",
                "message": f"Multiple distress indicators detected (score: {panic_indicators})",
                "indicators": panic_indicators
            }
        
        return {"anomaly": False}

    def analyze_tourist_behavior(self, tourist_id, location_history, planned_route=None, recent_activities=None):
        """Comprehensive behavior analysis"""
        anomalies = []
        
        if location_history:
            current_location = location_history[-1]
            
            # Check for location dropout
            dropout = self.detect_location_dropout(tourist_id, location_history)
            if dropout["anomaly"]:
                anomalies.append(dropout)
            
            # Check for prolonged inactivity
            inactivity = self.detect_prolonged_inactivity(tourist_id, location_history)
            if inactivity["anomaly"]:
                anomalies.append(inactivity)
            
            # Check for route deviation
            if planned_route:
                deviation = self.detect_route_deviation(tourist_id, planned_route, current_location)
                if deviation["anomaly"]:
                    anomalies.append(deviation)
            
            # Check for high-risk zone entry
            risk_alerts = self.detect_high_risk_zone_entry(current_location)
            for alert in risk_alerts:
                if alert["anomaly"]:
                    anomalies.append(alert)
        
        # Check for panic patterns
        if recent_activities:
            panic = self.detect_panic_pattern(tourist_id, recent_activities)
            if panic["anomaly"]:
                anomalies.append(panic)
        
        return {
            "tourist_id": tourist_id,
            "analysis_time": datetime.now().isoformat(),
            "anomalies_detected": len(anomalies),
            "anomalies": anomalies,
            "overall_risk_level": self.calculate_risk_level(anomalies)
        }

    def calculate_risk_level(self, anomalies):
        """Calculate overall risk level based on detected anomalies"""
        if not anomalies:
            return "LOW"
        
        high_severity_count = sum(1 for a in anomalies if a.get("severity") == "HIGH")
        medium_severity_count = sum(1 for a in anomalies if a.get("severity") == "MEDIUM")
        
        if high_severity_count >= 2 or (high_severity_count >= 1 and medium_severity_count >= 2):
            return "CRITICAL"
        elif high_severity_count >= 1 or medium_severity_count >= 2:
            return "HIGH"
        elif medium_severity_count >= 1:
            return "MEDIUM"
        else:
            return "LOW"

# Example usage and testing
if __name__ == "__main__":
    detector = TouristAnomalyDetector()
    
    # Sample location history
    location_history = [
        {"lat": 26.1445, "lng": 91.7362, "timestamp": "2024-01-15T10:00:00"},
        {"lat": 26.1446, "lng": 91.7363, "timestamp": "2024-01-15T11:00:00"},
        {"lat": 26.1447, "lng": 91.7364, "timestamp": "2024-01-15T12:00:00"},
        {"lat": 25.5001, "lng": 91.5001, "timestamp": "2024-01-15T13:00:00"},  # Near border (high risk)
    ]
    
    # Sample planned route
    planned_route = [
        {"lat": 26.1445, "lng": 91.7362, "name": "Guwahati"},
        {"lat": 26.7509, "lng": 94.2037, "name": "Kaziranga"},
        {"lat": 25.5788, "lng": 91.8933, "name": "Shillong"}
    ]
    
    # Sample recent activities
    recent_activities = [
        {"type": "location", "speed": 120, "timestamp": "2024-01-15T13:00:00"},
        {"type": "help_request", "timestamp": "2024-01-15T13:05:00"}
    ]
    
    # Analyze behavior
    analysis = detector.analyze_tourist_behavior(
        "TST-123456", 
        location_history, 
        planned_route, 
        recent_activities
    )
    
    print("=== AI Anomaly Detection Results ===")
    print(f"Tourist ID: {analysis['tourist_id']}")
    print(f"Analysis Time: {analysis['analysis_time']}")
    print(f"Anomalies Detected: {analysis['anomalies_detected']}")
    print(f"Overall Risk Level: {analysis['overall_risk_level']}")
    print("\nDetailed Anomalies:")
    
    for i, anomaly in enumerate(analysis['anomalies'], 1):
        print(f"\n{i}. {anomaly['type']} ({anomaly['severity']})")
        print(f"   Message: {anomaly['message']}")
        
    if analysis['overall_risk_level'] in ['HIGH', 'CRITICAL']:
        print(f"\n🚨 ALERT: Tourist requires immediate attention!")
        print("Recommended actions:")
        print("- Contact tourist immediately")
        print("- Dispatch nearest patrol unit")
        print("- Notify emergency contacts")
        print("- Generate automated E-FIR if no response")