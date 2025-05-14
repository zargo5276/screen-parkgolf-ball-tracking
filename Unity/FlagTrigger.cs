using UnityEngine;

public class FlagTrigger : MonoBehaviour
{
    public int holeNumber;
    private BallManager ballManager;

    void Start()
    {
        ballManager = FindObjectOfType<BallManager>();
    }

    void OnTriggerEnter(Collider other)
    {
        GameObject currentBall = ballManager.GetCurrentBall();

        // currentBall이 null이거나 currentHole이 유효하지 않으면 리턴
        if (currentBall == null || ballManager.GetCurrentHoleIndex() >= ballManager.balls.Length)
            return;

        if (other.gameObject == currentBall)
        {
            Debug.Log("공이 홀에 도착!");
            ballManager.NextHole();
        }
    }

}
