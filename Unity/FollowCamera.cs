using UnityEngine;

// 공을 따라가며 깃발을 바라보는 카메라
public class FollowCamera : MonoBehaviour
{
    public Transform targetBall;       // 따라갈 공
    public Transform targetFlag;       // 바라볼 깃발
    public Vector3 offset = new Vector3(0, 5, -7); // 공 기준 카메라 위치 오프셋

    void LateUpdate()
    {
        if (targetBall == null || targetFlag == null) return;

        // 카메라 위치는 공 기준 + 오프셋
        transform.position = targetBall.position + offset;

        // 깃발 방향을 바라보도록 회전
        transform.LookAt(targetFlag.position);
    }

    public void SetTarget(Transform ball, Transform flag) // 추적할 대상 설정
    {
        targetBall = ball;
        targetFlag = flag;
    }

    public void SetOffset(Vector3 newOffset) // 오프셋 값 설정
    {
        offset = newOffset;
    }
}
