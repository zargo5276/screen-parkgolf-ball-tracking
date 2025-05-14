using UnityEngine;
using UnityEngine.SceneManagement;


public class BallManager : MonoBehaviour
{
    public GameObject[] balls; // Ball_Hole1 ~ 5
    public GameObject[] flags; // Flag_Hole1 ~ 5 
    public FollowCamera followCamera; 
    public Vector3[] cameraOffsets;   // 홀별 카메라 오프셋 설정

    private Transform[] startPoints;
    private int currentHole = 0;

    void Awake()
    {
        startPoints = new Transform[balls.Length];
        for (int i = 0; i < balls.Length; i++)
        {
            GameObject sp = new GameObject("StartPoint_Hole" + (i + 1));
            sp.transform.position = balls[i].transform.position;
            sp.transform.rotation = balls[i].transform.rotation;
            startPoints[i] = sp.transform;
        }
    }

    void Start()
    {
        MoveBallToStart();
    }

    public void MoveBallToStart()
    {
        for (int i = 0; i < balls.Length; i++)
        {
            balls[i].SetActive(i == currentHole);

            // 디버그용 타격 초기화
            var hitter = balls[i].GetComponent<BallDebugHitter>();
            if (hitter != null)
            {
                hitter.ResetHit();
                hitter.flag = flags[i].transform;
            }

            if (i == currentHole)
            {
                balls[i].transform.position = startPoints[i].position;
                balls[i].transform.rotation = startPoints[i].rotation;

                if (followCamera != null)
                {
                    followCamera.SetTarget(balls[i].transform, flags[i].transform);

                    // 현재 홀의 카메라 오프셋 설정
                    if (cameraOffsets != null && i < cameraOffsets.Length)
                    {
                        followCamera.SetOffset(cameraOffsets[i]);
                    }
                }
            }
        }
    }

    public void ApplyBallSpeed()
    {
        GameObject currentBall = GetCurrentBall();
        BallVelocityReceiver receiver = currentBall.GetComponent<BallVelocityReceiver>();
        if (receiver != null)
        {
            receiver.ApplySpeedFromFile();
        }
    }

    public void NextHole()
    {
        currentHole++;
        if (currentHole < balls.Length)
        {
            MoveBallToStart();
        }
        else
        {
            Debug.Log("게임 종료! 메인 씬으로 이동합니다.");
            SceneManager.LoadScene("MainScene"); // 메인 씬으로 전환
        }
    }



    public GameObject GetCurrentBall()
    {
        return balls[currentHole];
    }

    public int GetCurrentHoleIndex()
    {
        return currentHole;
    }
}
