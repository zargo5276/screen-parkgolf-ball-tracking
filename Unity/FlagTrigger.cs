using UnityEngine;
using System.Collections;

public class FlagTrigger : MonoBehaviour
{
    public int holeNumber;
    private BallManager ballManager;
    private bool triggered = false;
    private Collider triggerCollider;

    void Start()
    {
        ballManager = FindObjectOfType<BallManager>();
        triggerCollider = GetComponent<Collider>();
    }

    void OnTriggerEnter(Collider other)
    {
        GameObject currentBall = ballManager.GetCurrentBall();

        if (triggered || currentBall == null || ballManager.GetCurrentHoleIndex() >= ballManager.balls.Length)
            return;

        if (other.gameObject == currentBall)
        {
            triggered = true;
            Debug.Log("공이 홀 영역에 들어옴");
            StartCoroutine(WaitForBallToStop(other.attachedRigidbody));
        }
    }

    IEnumerator WaitForBallToStop(Rigidbody ballRb)
    {
        // 공이 멈출 때까지 기다림
        while (ballRb.linearVelocity.magnitude > 0.05f)
        {
            yield return null;
        }

        // 공이 멈춘 후 위치가 Trigger 안에 있는지 확인
        if (triggerCollider.bounds.Contains(ballRb.position))
        {
            Debug.Log("공이 트리거 안에서 멈춤 - Goal!");
            StartCoroutine(HandleGoal());
        }
        else
        {
            Debug.Log("공이 트리거 밖에서 멈춤 - Goal 아님");
            triggered = false; // 다시 Goal 판정 가능하게
        }
    }

    IEnumerator HandleGoal()
    {
        UIManager.Instance?.ShowStateText("Goal!");

        ballManager.followCamera?.StopFollowing();

        Debug.Log("R 키를 누르면 다음 홀로 이동합니다.");
        yield return StartCoroutine(WaitForRKey());

        ballManager.NextHole();
    }

    IEnumerator WaitForRKey()
    {
        while (!Input.GetKeyDown(KeyCode.R))
        {
            yield return null;
        }
    }
}
