using UnityEngine;

public class FollowCamera : MonoBehaviour
{
    public Transform targetBall;       // 따라갈 공
    public Transform targetFlag;       // 바라볼 깃발
    public Vector3 offset = new Vector3(0, 5, -7); // 공 기준 카메라 위치 오프셋
    public Transform target;
    void LateUpdate()
    {
        if (targetBall == null || targetFlag == null) return;

        // 카메라 위치는 공 기준 + 오프셋
        transform.position = targetBall.position + offset;

        // 깃발 방향을 바라보도록 회전
        transform.LookAt(targetFlag.position);
    }

    public void SetTarget(Transform ball, Transform flag)
    {
        targetBall = ball;
        targetFlag = flag;
    }

    public void SetOffset(Vector3 newOffset)
    {
        offset = newOffset;
    }

    public void StopFollowing()
    {
        target = null;
    }

}
