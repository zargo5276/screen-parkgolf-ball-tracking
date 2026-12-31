using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
public class BallDebugHitter : MonoBehaviour
{
    public float hitForce = 30f;
    public Transform flag;

    private Rigidbody rb;
    private bool hasHit = false;

    void Start()
    {
        rb = GetComponent<Rigidbody>();
    }

    void Update()
    {
        if (!hasHit && Input.GetKeyDown(KeyCode.Space) && flag != null)
        {
            Vector3 direction = (flag.position - transform.position).normalized;
            rb.linearVelocity = direction * hitForce;
            hasHit = true;
            Debug.Log("스페이스바로 공을 타격했습니다.");
        }
    }

    public void ResetHit() => hasHit = false;
}
