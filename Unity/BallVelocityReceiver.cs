using UnityEngine;

public class BallVelocityReceiver : MonoBehaviour
{
    public float defaultSpeed = 5f;
    public BallManager ballManager; // 현재 홀 정보 등 제공

    public void ApplyBallPhysics(float speed, float angle)
    {
        if (ballManager == null)
        {
            
            return;
        }

        Transform ball = transform;
        Transform flag = ballManager.flags[ballManager.GetCurrentHoleIndex()].transform;

        // 공 → 깃발 방향
        Vector3 ballToFlag = (flag.position - ball.position).normalized;
        Quaternion flagForward = Quaternion.LookRotation(ballToFlag);

        // 외부 각도(예: 0=좌, 90=앞, 180=우) → Unity 회전 보정
        float adjustedAngle = angle - 90f;
        Quaternion shotRotation = flagForward * Quaternion.Euler(0, adjustedAngle, 0);

        Vector3 direction = shotRotation * Vector3.forward;

        Rigidbody rb = GetComponent<Rigidbody>();
        rb.linearVelocity = direction * speed;

        Debug.DrawRay(ball.position, direction * 5f, Color.red, 2f);
        Debug.Log($"🟢 적용된 방향: {direction}, 속도: {speed}");
    }
}
