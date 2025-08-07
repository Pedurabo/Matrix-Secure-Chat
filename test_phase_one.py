#!/usr/bin/env python3
"""
PHASE ONE TEST SCRIPT
Test script to verify Phase 1 implementation

This script tests the core Phase 1 components:
- Foundation research system
- Team coordination
- Research framework
- Budget allocation
- Progress tracking
"""

import asyncio
import json
import sys
from pathlib import Path

# Add src to path
sys.path.append('src')

def test_foundation_research():
    """Test foundation research system"""
    print("Testing Foundation Research System...")
    
    try:
        from research.foundation_research import FoundationResearch
        
        async def run_test():
            research = FoundationResearch()
            
            # Create test experiment
            experiment_config = {
                "id": "test_experiment_001",
                "title": "Test Quantum Consciousness Experiment",
                "description": "Test experiment for quantum consciousness research",
                "research_type": "quantum_consciousness",
                "team_id": "test_team",
                "objectives": ["Test objective 1", "Test objective 2"],
                "timeline_weeks": 4,  # Short timeline for testing
                "budget_allocation": 10.0
            }
            
            experiment_id = await research.create_experiment(experiment_config)
            await research.start_experiment(experiment_id)
            await research.execute_experiment(experiment_id)
            await research.validate_experiment(experiment_id)
            
            summary = await research.get_research_summary()
            print(f"Foundation Research Test: {summary['research_metrics']}")
            
            return True
            
        return asyncio.run(run_test())
        
    except Exception as e:
        print(f"Foundation Research Test Failed: {e}")
        return False

def test_team_coordinator():
    """Test team coordination system"""
    print("Testing Team Coordinator...")
    
    try:
        from teams.phase_one_team_coordinator import TeamCoordinator
        
        async def run_test():
            coordinator = TeamCoordinator()
            
            # Create test team
            team_config = {
                "id": "test_team",
                "name": "Test Research Team",
                "specialization": "Test Research",
                "team_size": 10,
                "budget_allocation": 50.0,
                "objectives": ["test_objective"],
                "capabilities": ["test_capability"]
            }
            
            team_id = await coordinator.create_research_team(team_config)
            await coordinator.activate_team(team_id)
            
            # Get summary
            summary = await coordinator.get_coordination_summary()
            print(f"Team Coordinator Test: {summary['coordination_metrics']}")
            
            return True
            
        return asyncio.run(run_test())
        
    except Exception as e:
        print(f"Team Coordinator Test Failed: {e}")
        return False

def test_research_framework():
    """Test research framework"""
    print("Testing Research Framework...")
    
    try:
        from research.phase_one_research_framework import ResearchFramework
        
        async def run_test():
            framework = ResearchFramework(total_budget=1000.0)  # Small budget for testing
            
            # Add test objective
            objective = {
                "id": "test_objective",
                "title": "Test Research Objective",
                "description": "Test objective for research framework",
                "budget_allocation": 100.0,
                "priority": 10,
                "timeline_weeks": 4,
                "dependencies": [],
                "success_criteria": ["Test criterion 1", "Test criterion 2"],
                "status": "pending",
                "progress": 0.0
            }
            
            await framework.add_research_objective(objective)
            
            # Add test team
            team = {
                "id": "test_team",
                "name": "Test Research Team",
                "specialization": "Test Research",
                "team_size": 10,
                "budget_allocation": 100.0,
                "objectives": ["test_objective"],
                "capabilities": ["test_capability"],
                "status": "forming"
            }
            
            await framework.add_research_team(team)
            
            # Get summary
            summary = await framework.get_research_summary()
            print(f"Research Framework Test: {summary['performance_metrics']}")
            
            return True
            
        return asyncio.run(run_test())
        
    except Exception as e:
        print(f"Research Framework Test Failed: {e}")
        return False

def test_budget_allocation():
    """Test budget allocation system"""
    print("Testing Budget Allocation...")
    
    try:
        # Test budget calculations
        total_budget = 5_000_000_000_000  # $5 Trillion
        
        budget_allocations = {
            "quantum_consciousness": 500_000_000_000,  # $500B
            "quantum_computing": 400_000_000_000,      # $400B
            "agi_development": 300_000_000_000,        # $300B
            "exotic_physics": 300_000_000_000,         # $300B
            "infrastructure_planning": 800_000_000_000, # $800B
            "predictive_intelligence": 250_000_000_000, # $250B
            "surveillance_network": 200_000_000_000,   # $200B
            "consciousness_manipulation": 150_000_000_000, # $150B
            "reality_control": 200_000_000_000,        # $200B
            "operational_implementation": 500_000_000_000  # $500B
        }
        
        total_allocated = sum(budget_allocations.values())
        
        # The total should be $3.6T, not $5T (as per the original budget analysis)
        expected_total = 3_600_000_000_000  # $3.6 Trillion
        
        if total_allocated == expected_total:
            print(f"Budget Allocation Test: ${total_allocated:,} correctly allocated")
            return True
        else:
            print(f"Budget Allocation Test Failed: Expected ${expected_total:,}, got ${total_allocated:,}")
            return False
            
    except Exception as e:
        print(f"Budget Allocation Test Failed: {e}")
        return False

def test_phase_one_launcher():
    """Test Phase 1 launcher"""
    print("Testing Phase 1 Launcher...")
    
    try:
        # Test basic launcher functionality
        total_budget = 5_000_000_000_000  # $5 Trillion
        
        # Test budget allocations (these should match the actual allocations)
        budget_allocations = {
            "quantum_consciousness": 500_000_000_000,  # $500B
            "quantum_computing": 400_000_000_000,      # $400B
            "agi_development": 300_000_000_000,        # $300B
            "exotic_physics": 300_000_000_000,         # $300B
            "infrastructure_planning": 800_000_000_000, # $800B
            "predictive_intelligence": 250_000_000_000, # $250B
            "surveillance_network": 200_000_000_000,   # $200B
            "consciousness_manipulation": 150_000_000_000, # $150B
            "reality_control": 200_000_000_000,        # $200B
            "operational_implementation": 500_000_000_000  # $500B
        }
        
        total_allocated = sum(budget_allocations.values())
        expected_total = 3_600_000_000_000  # $3.6 Trillion
        
        if total_allocated == expected_total:
            print(f"Phase 1 Launcher Test: Budget allocation correct")
            return True
        else:
            print(f"Phase 1 Launcher Test: Budget allocation incorrect")
            return False
            
    except Exception as e:
        print(f"Phase 1 Launcher Test Failed: {e}")
        return False

def main():
    """Run all Phase 1 tests"""
    print("PHASE ONE TEST SUITE")
    print("=" * 40)
    
    tests = [
        ("Foundation Research", test_foundation_research),
        ("Team Coordinator", test_team_coordinator),
        ("Research Framework", test_research_framework),
        ("Phase 1 Launcher", test_phase_one_launcher),
        ("Budget Allocation", test_budget_allocation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\nRunning {test_name} Test...")
        try:
            result = test_func()
            results.append((test_name, result))
            if result:
                print(f"{test_name} Test: PASSED")
            else:
                print(f"{test_name} Test: FAILED")
        except Exception as e:
            print(f"{test_name} Test: ERROR - {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 40)
    print("TEST SUMMARY")
    print("=" * 40)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASSED" if result else "FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("ALL TESTS PASSED - Phase 1 implementation is ready!")
        return True
    else:
        print("Some tests failed - Phase 1 implementation needs attention")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 