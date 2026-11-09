"""Verify UPDATING uses the existing allocator's unchanged pass-through path."""
import unittest
from unittest.mock import patch

from test_helm_allocation import ALLOCATOR, HLO, OUTPUT, requirement


UPDATING = "urn:ngsi-ld:ServiceComponentStatus:Updating"
RUNNING = "urn:ngsi-ld:ServiceComponentStatus:Running"


def assigned_update():
    item = requirement()
    component = item.service_component_definition
    actual = component.infrastructure_element
    actual.id = "urn:ngsi-ld:InfrastructureElement:actual-assigned"
    actual.hostname = "actual-worker"
    actual.container_technology = "Kubernetes"
    actual.domain.id = "urn:ngsi-ld:Domain:actual-domain"
    actual.low_level_orchestrator.id = "urn:ngsi-ld:LowLevelOrchestrator:actual"
    component.image = "https://charts.example.invalid|web:2.0"
    component.envVars[0].value = '{"replicaCount":3,"enabled":false}'
    return item


class HelmUpdateAllocatorTests(unittest.TestCase):
    def test_actual_assignment_survives_without_candidates(self):
        item = assigned_update()
        del item.infrastructure_element_candidates[:]
        expected = item.service_component_definition.SerializeToString()
        with patch.object(OUTPUT, "CBClient") as client:
            client.return_value.query_entity.return_value = {"serviceComponentStatus": UPDATING}
            result = OUTPUT.get_service_allocation(item)
        self.assertEqual(result.new_allocated_service_component.SerializeToString(), expected)
        self.assertFalse(result.HasField("old_allocated_infrastructure_element"))

    def test_conflicting_original_candidates_cannot_move_an_update(self):
        item = assigned_update()
        self.assertNotIn(item.service_component_definition.infrastructure_element.id,
                         [candidate.id for candidate in item.infrastructure_element_candidates])
        with patch.object(OUTPUT, "CBClient") as client:
            client.return_value.query_entity.return_value = {"serviceComponentStatus": UPDATING}
            result = OUTPUT.get_service_allocation(item)
        self.assertEqual(result.new_allocated_service_component, item.service_component_definition)
        self.assertEqual(result.new_allocated_service_component.infrastructure_element.domain.id,
                         "urn:ngsi-ld:Domain:actual-domain")

    def test_subset_update_forwards_nonactionable_component_without_allocation(self):
        update = assigned_update()
        untouched = ALLOCATOR.ServiceComponentRequirement()
        untouched.service_component_definition.id = "urn:ngsi-ld:Service:demo:Component:untouched"
        untouched.service_component_definition.service.id = "urn:ngsi-ld:Service:demo"
        before = untouched.SerializeToString()
        states = {update.service_component_definition.id: UPDATING,
                  untouched.service_component_definition.id: RUNNING}
        with patch.object(OUTPUT, "CBClient") as client:
            client.return_value.query_entity.side_effect = lambda entity_id, **kwargs: {
                "serviceComponentStatus": states[entity_id]}
            output = OUTPUT.create_service_component_allocation([untouched, update])
        restored = ALLOCATOR.HLODeploymentEngineOutput.FromString(output.SerializeToString())
        self.assertEqual(untouched.SerializeToString(), before)
        self.assertEqual(restored.service_component_allocations[0].new_allocated_service_component,
                         untouched.service_component_definition)
        self.assertEqual(restored.service_component_allocations[1].new_allocated_service_component,
                         update.service_component_definition)
        component = restored.service_component_allocations[1].new_allocated_service_component
        self.assertEqual((component.containerType, component.namespace, component.timeout),
                         ("HelmChart", "workloads", "120"))
        self.assertEqual((component.credentials.username, component.credentials.password),
                         ("reader", "secret"))
        self.assertEqual(component.envVars[0].value, '{"replicaCount":3,"enabled":false}')


if __name__ == "__main__":
    unittest.main()
