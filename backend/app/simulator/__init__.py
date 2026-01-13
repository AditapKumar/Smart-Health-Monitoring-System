import random
import asyncio
from datetime import datetime
from app.services.database import get_users_by_role, create_vitals


class VitalsSimulator:
    """Generate realistic medical vitals for patients"""
    
    # Normal range vitals (stable)
    NORMAL_HR = (90, 100)  # beats per minute
    NORMAL_SPO2 = (97, 100)  # oxygen saturation %
    NORMAL_TEMP = (37, 37.2)  # Celsius
    
    # Elevated range vitals (but still realistic)
    ELEVATED_HR = (90, 120)  # bpm
    ELEVATED_SPO2 = (92, 98)  # %
    ELEVATED_TEMP = (37.5, 38.5)  # Celsius
    
    @staticmethod
    def generate_vitals(profile: str = "normal") -> dict:
        """
        Generate vitals for a patient
        
        Args:
            profile: "normal" for stable vitals, "elevated" for higher vitals
            
        Returns:
            dict with heart_rate, spo2, temperature
        """
        # if profile == "elevated":
        #     hr = random.randint(*VitalsSimulator.ELEVATED_HR)
        #     spo2 = random.randint(*VitalsSimulator.ELEVATED_SPO2)
        #     temp = round(random.uniform(*VitalsSimulator.ELEVATED_TEMP), 1)
        if profile == "normal":
            hr = random.randint(*VitalsSimulator.NORMAL_HR)
            spo2 = random.randint(*VitalsSimulator.NORMAL_SPO2)
            temp = round(random.uniform(*VitalsSimulator.NORMAL_TEMP), 1)
        
        return {
            "heart_rate": hr,
            "spo2": spo2,
            "temperature": temp,
            "timestamp": datetime.utcnow()
        }
    
    @staticmethod
    async def simulate_patient_vitals(patient_id: str, interval: int = 5, profile: str = "normal"):
        """
        Simulate vitals continuously for a patient
        
        Args:
            patient_id: ID of patient
            interval: seconds between readings
            profile: "normal" or "elevated"
        """
        while True:
            vitals = VitalsSimulator.generate_vitals(profile)
            vitals["patient_id"] = patient_id
            
            try:
                await create_vitals(vitals)
            except Exception as e:
                print(f"Error creating vitals for patient {patient_id}: {e}")
            
            await asyncio.sleep(interval)
    
    @staticmethod
    async def run_simulator(interval: int = 5):
        """
        Run vitals simulator for all patients
        
        Generates vitals for each patient with randomized profiles.
        Some patients get normal readings, others elevated.
        
        Args:
            interval: seconds between readings
        """
        tasks = []
        
        # Get all patients
        patients = await get_users_by_role("patient")
        
        if not patients:
            print("No patients found")
            return
        
        print(f"Starting vitals simulation for {len(patients)} patients...")
        
        # Create tasks for each patient
        for patient in patients:
            patient_id = str(patient["_id"])
            
            # Randomly assign profile
            profile = random.choice(["normal"])
            
            task = VitalsSimulator.simulate_patient_vitals(
                patient_id=patient_id,
                interval=interval,
                profile=profile
            )
            tasks.append(task)
        
        # Run all tasks concurrently
        await asyncio.gather(*tasks)
